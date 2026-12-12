-- Ronda 86 (12-12-2026, decisión del autor): cuentas por correo, la billetera de tokens en la nube y los pagos con
-- Mercado Pago México, en modo pruebas. MONETIZACION sigue apagado: nada de esto cobra al público todavía.
--
--   * cuentas_billetera: el saldo de quien inició sesión con su correo (sin contraseña). Quien no inicia sesión sigue
--     con su billetera del navegador (assets/auditor/js/tokens.js), como siempre.
--   * movimientos_tokens: el libro mayor. Solo se agrega: nunca se cambia ni se borra un renglón (salvo al darse de
--     baja la cuenta entera).
--   * pagos_mp: cada intento de pago y lo que Mercado Pago dijo de él. Nunca un número de tarjeta: eso solo lo ve
--     Mercado Pago.
--   * billetera_tabla: lo que da y lo que gasta cada acción. Es el espejo de monetizacion.PRECIO_FUNDADOR;
--     herramientas/prueba_pagos_mp.py detiene la revisión si difieren en un solo token. Si la tabla del Precio
--     Fundador cambia, entra una migración nueva que actualice estos renglones.
--
-- Nadie (ni anon ni authenticated) escribe directo en estas tablas: el saldo solo lo mueven las funciones de abajo.
-- Quien tiene cuenta lee su renglón y sus movimientos; la administración (es_admin(), dos factores) ve el resumen.

create table public.billetera_tabla (
  clave text primary key check (clave ~ '^[a-z_]{3,30}$'),
  valor integer not null check (valor > 0)
);
insert into public.billetera_tabla (clave, valor) values
  ('bienvenida', 35), ('pregunta', 2), ('dictamen', 10), ('inspector', 17), ('servicio', 17), ('semaforo', 17), ('lote', 17);
alter table public.billetera_tabla enable row level security;
revoke all on public.billetera_tabla from anon, authenticated;

create table public.cuentas_billetera (
  user_id            uuid primary key references auth.users (id) on delete cascade,
  saldo_tokens       integer not null default 0 check (saldo_tokens >= 0),
  plan_activo        text not null default 'libre' check (plan_activo in ('libre', 'pro', 'pyme')),
  plan_vence_en      timestamptz,
  libre_renovado_mes text check (libre_renovado_mes is null or libre_renovado_mes ~ '^\d{4}-\d{2}$'),
  conciliado_local   boolean not null default false,
  actualizado_en     timestamptz not null default now()
);

create table public.movimientos_tokens (
  id              bigint generated always as identity primary key,
  user_id         uuid not null references auth.users (id) on delete cascade,
  tipo            text not null check (tipo in ('bienvenida', 'renovacion_libre', 'conciliacion_local', 'recarga_mp', 'suscripcion_mp',
                                                'codigo_piloto', 'consumo', 'devolucion')),
  delta           integer not null,
  saldo_despues   integer not null check (saldo_despues >= 0),
  -- La acción que gastó (una clave de billetera_tabla) y la huella de lo pagado: un número sacado de la pregunta o
  -- del enlace, nunca la pregunta. Sirve para no cobrar dos veces lo mismo en otro dispositivo.
  accion          text check (accion is null or accion ~ '^[a-z_]{3,30}$'),
  huella          text check (huella is null or huella ~ '^[a-z_]{3,30}:[0-9a-z|:._-]{1,80}$'),
  pago_externo_id text,
  creado_en       timestamptz not null default now()
);
-- Un pago, un canje o un pase solo se acreditan una vez (los renglones sin referencia externa no chocan).
create unique index movimientos_pago_unico on public.movimientos_tokens (pago_externo_id) where pago_externo_id is not null;
create index movimientos_de_cuenta on public.movimientos_tokens (user_id, id desc);
create index movimientos_huella on public.movimientos_tokens (user_id, huella) where huella is not null;

create table public.pagos_mp (
  id                 uuid primary key default gen_random_uuid(),
  user_id            uuid references auth.users (id) on delete set null,
  producto_id        text not null check (producto_id ~ '^[a-z0-9]{2,12}$'),
  tipo_flujo         text not null check (tipo_flujo in ('preference', 'preapproval')),
  mp_id              text unique,
  estado             text not null default 'creado' check (length(estado) between 2 and 40),
  monto_mxn          numeric(12, 2) not null check (monto_mxn > 0),
  tokens_acreditados integer not null default 0 check (tokens_acreditados >= 0),
  modo_prueba        boolean not null,
  creado_en          timestamptz not null default now(),
  actualizado_en     timestamptz not null default now()
);
create index pagos_mp_de_cuenta on public.pagos_mp (user_id, creado_en desc);

-- Los canjes de códigos piloto que ya pasaron a una cuenta: cada canje se acredita una sola vez.
create table public.canjes_acreditados (
  canje_id bigint primary key references public.canjes (id) on delete cascade,
  user_id  uuid references auth.users (id) on delete set null,
  en       timestamptz not null default now()
);

alter table public.cuentas_billetera enable row level security;
alter table public.movimientos_tokens enable row level security;
alter table public.pagos_mp enable row level security;
alter table public.canjes_acreditados enable row level security;

create policy "cada quien ve su billetera" on public.cuentas_billetera
  for select to authenticated using (user_id = auth.uid());
create policy "cada quien ve sus movimientos" on public.movimientos_tokens
  for select to authenticated using (user_id = auth.uid());
create policy "cada quien ve sus pagos" on public.pagos_mp
  for select to authenticated using (user_id = auth.uid());

revoke all on public.cuentas_billetera, public.movimientos_tokens, public.pagos_mp, public.canjes_acreditados from anon, authenticated;
grant select on public.cuentas_billetera, public.movimientos_tokens, public.pagos_mp to authenticated;

-- El libro mayor no se corrige: un error se compensa con otro renglón. Solo se borra en cascada, con la cuenta.
create or replace function public.movimientos_inalterables() returns trigger
language plpgsql as $$
begin
  if tg_op = 'UPDATE' or pg_trigger_depth() = 1 then
    raise exception 'el libro de movimientos no se cambia ni se borra';
  end if;
  return old;
end;
$$;
create trigger movimientos_inalterables before update or delete on public.movimientos_tokens
  for each row execute function public.movimientos_inalterables();

create or replace function public.billetera_valor(p_clave text) returns integer
language sql stable security definer set search_path = public as $$
  select valor from public.billetera_tabla where clave = p_clave;
$$;

-- Apunta un movimiento y deja el saldo. Interna: solo la llaman las funciones de este archivo.
create or replace function public.billetera_apunta(p_user uuid, p_tipo text, p_delta integer, p_accion text default null,
  p_huella text default null, p_externo text default null)
returns integer
language plpgsql security definer set search_path = public as $$
declare
  v_saldo integer;
begin
  update public.cuentas_billetera set saldo_tokens = saldo_tokens + p_delta, actualizado_en = now()
    where user_id = p_user and saldo_tokens + p_delta >= 0 returning saldo_tokens into v_saldo;
  if not found then
    raise exception 'saldo insuficiente o cuenta inexistente';
  end if;
  insert into public.movimientos_tokens (user_id, tipo, delta, saldo_despues, accion, huella, pago_externo_id)
    values (p_user, p_tipo, p_delta, v_saldo, p_accion, p_huella, p_externo);
  return v_saldo;
end;
$$;

-- Los tokens de los códigos piloto que canjeó un pase y todavía no pasan a ninguna cuenta. Los marca como pasados.
create or replace function public.billetera_canjes(p_user uuid, p_pase uuid)
returns integer
language plpgsql security definer set search_path = public as $$
declare
  v_total integer := 0;
begin
  if p_pase is null then
    return 0;
  end if;
  with nuevos as (
    insert into public.canjes_acreditados (canje_id, user_id)
      select c.id, p_user from public.canjes c join public.codigos k on k.id = c.codigo_id
        where c.pase_id = p_pase and not k.revocado and k.tokens is not null
      on conflict (canje_id) do nothing
      returning canje_id)
  select coalesce(sum(k.tokens), 0) into v_total
    from nuevos n join public.canjes c on c.id = n.canje_id join public.codigos k on k.id = c.codigo_id;
  return v_total;
end;
$$;

-- El estado de la cuenta, como lo lee la página.
create or replace function public.billetera_estado(p_user uuid)
returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object('ok', true, 'saldo', b.saldo_tokens, 'plan', b.plan_activo, 'plan_vence', b.plan_vence_en,
    'movimientos', coalesce((select jsonb_agg(jsonb_build_object('f', m.creado_en, 'n', m.delta, 'c', coalesce(m.accion, m.tipo)) order by m.id desc)
      from (select * from public.movimientos_tokens where user_id = p_user order by id desc limit 30) m), '[]'::jsonb))
  from public.cuentas_billetera b where b.user_id = p_user;
$$;

-- Abrir la billetera al iniciar sesión. La primera vez nace con la bienvenida del plan Libre y concilia, una sola
-- vez, el saldo que traía el navegador: GREATEST(bienvenida, saldo local), con un tope que la base comprueba: la
-- bienvenida más los tokens de los códigos piloto que de verdad canjeó ese navegador (su pase) y que no han pasado
-- a otra cuenta. Así nadie pierde lo de su código, y nadie fabrica tokens escribiendo un saldo en su navegador ni
-- abriendo otra cuenta. Después, cada mes calendario quien tiene menos que la bienvenida vuelve a ella (a nadie se
-- le resta), y los códigos que canjee con la sesión abierta pasan enteros.
create or replace function public.billetera_abre(p_saldo_local integer default null, p_pase uuid default null)
returns jsonb
language plpgsql security definer set search_path = public as $$
declare
  v_user uuid := auth.uid();
  v_bien integer := public.billetera_valor('bienvenida');
  v_mes text := to_char(now() at time zone 'America/Mexico_City', 'YYYY-MM');
  b public.cuentas_billetera;
  v_cod integer;
  v_meta integer;
begin
  if v_user is null then
    raise exception 'hace falta iniciar sesión';
  end if;
  insert into public.cuentas_billetera (user_id, libre_renovado_mes) values (v_user, v_mes) on conflict (user_id) do nothing;
  select * into b from public.cuentas_billetera where user_id = v_user for update;
  if not b.conciliado_local then
    perform public.billetera_apunta(v_user, 'bienvenida', v_bien);
    v_cod := public.billetera_canjes(v_user, p_pase);
    v_meta := greatest(v_bien, least(coalesce(p_saldo_local, 0), v_bien + v_cod));
    if v_meta > v_bien then
      perform public.billetera_apunta(v_user, 'conciliacion_local', v_meta - v_bien, null, null,
        case when p_pase is null then null else 'pase:' || p_pase::text end);
    end if;
    update public.cuentas_billetera set conciliado_local = true where user_id = v_user;
  else
    if b.libre_renovado_mes is distinct from v_mes then
      if b.saldo_tokens < v_bien then
        perform public.billetera_apunta(v_user, 'renovacion_libre', v_bien - b.saldo_tokens);
      end if;
      update public.cuentas_billetera set libre_renovado_mes = v_mes where user_id = v_user;
    end if;
    v_cod := public.billetera_canjes(v_user, p_pase);
    if v_cod > 0 then
      perform public.billetera_apunta(v_user, 'codigo_piloto', v_cod);
    end if;
  end if;
  -- Un plan vencido vuelve a Libre (los tokens que ya tenía se quedan).
  update public.cuentas_billetera set plan_activo = 'libre', plan_vence_en = null
    where user_id = v_user and plan_activo <> 'libre' and plan_vence_en is not null and plan_vence_en < now();
  return public.billetera_estado(v_user);
end;
$$;

-- Lo que una huella lleva pagado y no devuelto.
create or replace function public.billetera_pagada(p_user uuid, p_huella text) returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce(sum(case tipo when 'consumo' then 1 when 'devolucion' then -1 else 0 end), 0) > 0
    from public.movimientos_tokens where user_id = p_user and huella = p_huella;
$$;

-- Cobrar una acción: atómico, con el costo de la tabla (el navegador nunca dice cuánto) y sin cobrar dos veces lo
-- mismo. Si no alcanza, no descuenta nada y lo dice.
create or replace function public.billetera_cobra(p_accion text, p_huella text default null)
returns jsonb
language plpgsql security definer set search_path = public as $$
declare
  v_user uuid := auth.uid();
  v_costo integer := public.billetera_valor(p_accion);
  v_saldo integer;
begin
  if v_user is null then
    raise exception 'hace falta iniciar sesión';
  end if;
  if v_costo is null or p_accion = 'bienvenida' then
    raise exception 'esa acción no está en la tabla';
  end if;
  select saldo_tokens into v_saldo from public.cuentas_billetera where user_id = v_user for update;
  if not found then
    raise exception 'la billetera no está abierta';
  end if;
  if p_huella is not null and public.billetera_pagada(v_user, p_huella) then
    return jsonb_build_object('ok', true, 'saldo', v_saldo, 'ya', true);
  end if;
  if v_saldo < v_costo then
    return jsonb_build_object('ok', false, 'motivo', 'saldo', 'saldo', v_saldo, 'costo', v_costo);
  end if;
  v_saldo := public.billetera_apunta(v_user, 'consumo', -v_costo, p_accion, p_huella);
  return jsonb_build_object('ok', true, 'saldo', v_saldo);
end;
$$;

-- Devolver lo cobrado por una pregunta que el Auditor no supo contestar: solo lo que esa huella pagó, una vez.
create or replace function public.billetera_devuelve(p_accion text, p_huella text)
returns jsonb
language plpgsql security definer set search_path = public as $$
declare
  v_user uuid := auth.uid();
  v_costo integer;
  v_saldo integer;
begin
  if v_user is null then
    raise exception 'hace falta iniciar sesión';
  end if;
  select saldo_tokens into v_saldo from public.cuentas_billetera where user_id = v_user for update;
  if not found or p_huella is null or not public.billetera_pagada(v_user, p_huella) then
    return jsonb_build_object('ok', false, 'saldo', v_saldo);
  end if;
  select -delta into v_costo from public.movimientos_tokens
    where user_id = v_user and huella = p_huella and tipo = 'consumo' and accion = p_accion order by id desc limit 1;
  if v_costo is null then
    return jsonb_build_object('ok', false, 'saldo', v_saldo);
  end if;
  v_saldo := public.billetera_apunta(v_user, 'devolucion', v_costo, p_accion, p_huella);
  return jsonb_build_object('ok', true, 'saldo', v_saldo);
end;
$$;

-- Acreditar un pago que Mercado Pago ya confirmó. Solo la llama la función mp-webhook (llave de servicio), después
-- de preguntarle a Mercado Pago el estado, la moneda y el monto. Es idempotente: el mismo pago (p_pago_mp) reenviado
-- diez veces acredita una sola vez.
create or replace function public.billetera_acredita_pago(p_intento uuid, p_pago_mp text, p_tokens integer, p_estado text default 'approved')
returns jsonb
language plpgsql security definer set search_path = public as $$
declare
  i public.pagos_mp;
  v_saldo integer;
  v_ref text := 'mp:' || p_pago_mp;
begin
  if p_pago_mp is null or p_pago_mp !~ '^[0-9A-Za-z_-]{1,64}$' or p_tokens is null or p_tokens <= 0 then
    raise exception 'pago mal formado';
  end if;
  select * into i from public.pagos_mp where id = p_intento for update;
  if not found or i.user_id is null then
    return jsonb_build_object('ok', false, 'motivo', 'sin_intento');
  end if;
  if exists (select 1 from public.movimientos_tokens where pago_externo_id = v_ref) then
    return jsonb_build_object('ok', true, 'repetido', true);
  end if;
  insert into public.cuentas_billetera (user_id, libre_renovado_mes, conciliado_local)
    values (i.user_id, to_char(now() at time zone 'America/Mexico_City', 'YYYY-MM'), false) on conflict (user_id) do nothing;
  v_saldo := public.billetera_apunta(i.user_id, case i.tipo_flujo when 'preapproval' then 'suscripcion_mp' else 'recarga_mp' end,
    p_tokens, null, null, v_ref);
  update public.pagos_mp set estado = left(p_estado, 40), tokens_acreditados = tokens_acreditados + p_tokens, actualizado_en = now()
    where id = i.id;
  if i.tipo_flujo = 'preapproval' and i.producto_id in ('pro', 'pyme') then
    -- El plan abre un mes desde este cobro, o desde donde ya llegaba si se cobró antes de vencer.
    update public.cuentas_billetera set plan_activo = i.producto_id,
      plan_vence_en = greatest(coalesce(plan_vence_en, now()), now()) + interval '1 month' where user_id = i.user_id;
  end if;
  return jsonb_build_object('ok', true, 'saldo', v_saldo);
end;
$$;

-- Lo que Mercado Pago dice de un intento que no acredita (pendiente, rechazado, cancelado…).
create or replace function public.pago_mp_estado(p_intento uuid, p_estado text, p_mp_id text default null)
returns void
language sql security definer set search_path = public as $$
  update public.pagos_mp set estado = left(p_estado, 40), mp_id = coalesce(mp_id, p_mp_id), actualizado_en = now() where id = p_intento;
$$;

-- El resumen para el panel: solo conteos y sumas, nunca un correo.
create or replace function public.pagos_resumen()
returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not public.es_admin() then
    raise exception 'solo la administración ve el resumen de pagos';
  end if;
  return jsonb_build_object(
    'cuentas', (select count(*) from public.cuentas_billetera),
    'tokens', (select coalesce(sum(saldo_tokens), 0) from public.cuentas_billetera),
    'planes', (select coalesce(jsonb_object_agg(plan_activo, n), '{}'::jsonb) from (select plan_activo, count(*) n from public.cuentas_billetera group by 1) x),
    'pagos', (select coalesce(jsonb_agg(jsonb_build_object('estado', estado, 'prueba', modo_prueba, 'n', n, 'tokens', t) order by modo_prueba, estado), '[]'::jsonb)
              from (select estado, modo_prueba, count(*) n, sum(tokens_acreditados) t from public.pagos_mp group by 1, 2) y));
end;
$$;

revoke all on function public.billetera_valor(text), public.billetera_apunta(uuid, text, integer, text, text, text),
  public.billetera_canjes(uuid, uuid), public.billetera_estado(uuid), public.billetera_pagada(uuid, text),
  public.billetera_acredita_pago(uuid, text, integer, text), public.pago_mp_estado(uuid, text, text),
  public.movimientos_inalterables() from public, anon, authenticated;
grant execute on function public.billetera_acredita_pago(uuid, text, integer, text), public.pago_mp_estado(uuid, text, text),
  public.billetera_estado(uuid) to service_role;
revoke all on function public.billetera_abre(integer, uuid), public.billetera_cobra(text, text), public.billetera_devuelve(text, text),
  public.pagos_resumen() from public, anon;
grant execute on function public.billetera_abre(integer, uuid), public.billetera_cobra(text, text), public.billetera_devuelve(text, text),
  public.pagos_resumen() to authenticated;
