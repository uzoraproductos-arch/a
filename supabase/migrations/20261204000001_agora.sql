-- Ronda 63 (04-12-2026): El Ágora en vivo, con moderación previa.
--
-- La red social cívica de Comunidad (participa.html y agora.html) deja de vivir solo en el navegador: las
-- publicaciones, las réplicas y los respaldos son compartidos entre todos los visitantes. Nada de un tercero aparece
-- en público sin que la administración lo apruebe antes.
--
--   * agora_hilos y agora_replicas: toda publicación nace «pendiente». Solo agora_modera(), con es_admin() (dos
--     factores), la pasa a «publicado», «rechazado» u «oculto»; agora_fija() fija un debate arriba del muro. Cada
--     decisión queda en la Bitácora.
--   * Identidad pública: un seudónimo y un color de avatar. No se guarda nombre, correo, teléfono ni la huella de la
--     conexión de quien publica.
--   * Tres candados contra datos personales: el navegador avisa, la función «agora» los cambia por su marca
--     (sinIdentidad) y aquí la tabla rechaza lo que todavía parezca un correo, un RFC, una CURP o un teléfono
--     (agora_sin_datos). Las cifras del debate sí se guardan: un argumento sobre el gasto las necesita.
--   * agora_apoyos: un respaldo por huella y por hilo. La huella es un resumen SHA-256 de la conexión con sal y de un
--     identificador al azar del navegador: no se puede regresar de ella a la IP. El público nunca lee esta tabla;
--     solo ve el contador del hilo.
--   * agora_reportes: el reporte ciudadano de contenido indebido y la solicitud de retiro. No oculta nada solo: lo
--     ve la administración, que decide.
--   * El público solo lee lo publicado, y de ello solo las columnas de la publicación (nunca la nota de la
--     administración). No escribe, cambia ni borra: toda escritura pasa por la función «agora» (llave de servicio).
--   * Conservación: lo rechazado y lo oculto se borra a los 6 meses; los reportes atendidos, también.

-- El tercer candado. Las ligas se apartan antes de revisar: una dirección del DOF o de la ASF puede traer muchos
-- dígitos seguidos, y eso no es un teléfono.
create or replace function public.agora_sin_datos(p text)
returns boolean
language sql immutable
as $$
  select p is null or (
        regexp_replace(p, 'https://[^\s<>"'']+', ' ', 'g') !~ '[[:alnum:]._+-]+@[[:alnum:]-]+\.[[:alnum:]-]+'
    and regexp_replace(p, 'https://[^\s<>"'']+', ' ', 'g') !~ '\d{10,}'
    and regexp_replace(p, 'https://[^\s<>"'']+', ' ', 'g') !~ '(^|[^A-Za-z0-9])[A-Za-zÑñ]{4}\d{6}[HMhm][A-Za-zÑñ]{5}[A-Za-z0-9]\d($|[^A-Za-z0-9])'
    and regexp_replace(p, 'https://[^\s<>"'']+', ' ', 'g') !~ '(^|[^A-Za-z0-9])[A-Za-zÑñ&]{3,4}-?\d{6}-?[A-Za-z0-9]{3}($|[^A-Za-z0-9])'
    and regexp_replace(p, 'https://[^\s<>"'']+', ' ', 'g') !~ '(^|[^0-9$,.])\(?\d{2,3}\)?[ .-]\d{3,4}[ .-]\d{4}($|[^0-9,.])'
  );
$$;

create table public.agora_hilos (
  id             bigint generated always as identity primary key,
  estado         text not null default 'pendiente' check (estado in ('pendiente', 'publicado', 'rechazado', 'oculto')),
  postura        text not null check (postura in ('dato_doc', 'pregunta', 'replica', 'alerta')),
  tema_id        text not null default 'general' check (tema_id in ('presupuesto', 'megaobras', 'deuda', 'municipios', 'salud', 'ambiente',
                   'antilavado', 'fiscal', 'fraude', 'legislativo', 'judicial', 'politicos', 'general')),
  seudonimo      text not null check (seudonimo ~ '^@[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9_.-]{2,30}$'),
  color          text not null default '#334155' check (color ~ '^#[0-9a-f]{6}$'),
  tesis          text not null check (char_length(tesis) between 8 and 160),
  contenido      text not null check (char_length(contenido) between 8 and 1200),
  fuente_url     text check (fuente_url is null or (fuente_url ~ '^https://[^\s<>"''@]+\.[^\s<>"''@]+$' and char_length(fuente_url) <= 400)),
  fijado         boolean not null default false,
  apoyos         integer not null default 0 check (apoyos >= 0),
  nota_admin     text check (nota_admin is null or char_length(nota_admin) <= 300),
  creado_en      timestamptz not null default now(),
  actualizado_en timestamptz not null default now(),
  publicado_en   timestamptz,
  constraint agora_hilo_sin_datos check (public.agora_sin_datos(seudonimo) and public.agora_sin_datos(tesis) and public.agora_sin_datos(contenido)),
  constraint agora_hilo_publicado_con_fecha check (estado <> 'publicado' or publicado_en is not null),
  constraint agora_hilo_fijado_publicado check (not fijado or estado = 'publicado')
);
create index agora_hilos_muro on public.agora_hilos (estado, fijado desc, publicado_en desc);

create table public.agora_replicas (
  id             bigint generated always as identity primary key,
  hilo_id        bigint not null references public.agora_hilos (id) on delete cascade,
  estado         text not null default 'pendiente' check (estado in ('pendiente', 'publicado', 'rechazado', 'oculto')),
  tipo           text not null default 'contrapunto' check (tipo in ('contrapunto', 'coincidencia', 'dato', 'pregunta')),
  seudonimo      text not null check (seudonimo ~ '^@[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9_.-]{2,30}$'),
  color          text not null default '#334155' check (color ~ '^#[0-9a-f]{6}$'),
  contenido      text not null check (char_length(contenido) between 4 and 800),
  fuente_url     text check (fuente_url is null or (fuente_url ~ '^https://[^\s<>"''@]+\.[^\s<>"''@]+$' and char_length(fuente_url) <= 400)),
  nota_admin     text check (nota_admin is null or char_length(nota_admin) <= 300),
  creado_en      timestamptz not null default now(),
  actualizado_en timestamptz not null default now(),
  publicado_en   timestamptz,
  constraint agora_replica_sin_datos check (public.agora_sin_datos(seudonimo) and public.agora_sin_datos(contenido)),
  constraint agora_replica_publicada_con_fecha check (estado <> 'publicado' or publicado_en is not null)
);
create index agora_replicas_hilo on public.agora_replicas (hilo_id, estado, publicado_en);

create table public.agora_apoyos (
  hilo_id   bigint not null references public.agora_hilos (id) on delete cascade,
  huella    text not null check (huella ~ '^[0-9a-f]{64}$'),
  creado_en timestamptz not null default now(),
  primary key (hilo_id, huella)
);

create table public.agora_reportes (
  id         bigint generated always as identity primary key,
  hilo_id    bigint references public.agora_hilos (id) on delete cascade,
  replica_id bigint references public.agora_replicas (id) on delete cascade,
  motivo     text not null check (motivo in ('datos_personales', 'odio', 'suplantacion', 'spam', 'retiro', 'otro')),
  detalle    text check (detalle is null or (char_length(detalle) <= 300 and public.agora_sin_datos(detalle))),
  huella     text not null check (huella ~ '^[0-9a-f]{64}$'),
  estado     text not null default 'nuevo' check (estado in ('nuevo', 'atendido')),
  creado_en  timestamptz not null default now(),
  constraint agora_reporte_de_algo check ((hilo_id is null) <> (replica_id is null))
);
create unique index agora_reportes_hilo on public.agora_reportes (hilo_id, huella) where hilo_id is not null;
create unique index agora_reportes_replica on public.agora_reportes (replica_id, huella) where replica_id is not null;

-- La seguridad por renglón. El público lee solo lo publicado (y una réplica, solo si su hilo también lo está), y de
-- ello solo las columnas de la publicación. Los respaldos y los reportes no los lee nadie de fuera.
alter table public.agora_hilos enable row level security;
alter table public.agora_replicas enable row level security;
alter table public.agora_apoyos enable row level security;
alter table public.agora_reportes enable row level security;
create policy "el público lee los hilos publicados" on public.agora_hilos
  for select to anon, authenticated using (estado = 'publicado');
create policy "el público lee las réplicas publicadas" on public.agora_replicas
  for select to anon, authenticated using (estado = 'publicado'
    and exists (select 1 from public.agora_hilos h where h.id = hilo_id and h.estado = 'publicado'));
revoke all on public.agora_hilos, public.agora_replicas, public.agora_apoyos, public.agora_reportes from anon, authenticated;
grant select (id, estado, postura, tema_id, seudonimo, color, tesis, contenido, fuente_url, fijado, apoyos, publicado_en)
  on public.agora_hilos to anon, authenticated;
grant select (id, hilo_id, estado, tipo, seudonimo, color, contenido, fuente_url, publicado_en)
  on public.agora_replicas to anon, authenticated;

-- ---------------------------------------------------------------------------------------------------------------
-- Lo que usa la función «agora» (solo la llave de servicio).

-- El muro: los hilos publicados (los fijados primero) con sus réplicas publicadas. Nunca devuelve otra cosa.
-- Con la huella de quien mira, dice además cuáles respalda («mio»), sin enseñar la huella de nadie.
create or replace function public.agora_muro(p_limite integer default 80, p_huella text default null)
returns jsonb
language sql stable security definer set search_path = public
as $$
  select coalesce(jsonb_agg(x.j order by x.fijado desc, x.publicado_en desc), '[]'::jsonb)
  from (
    select h.fijado, h.publicado_en, jsonb_build_object(
        'id', h.id, 'postura', h.postura, 'tema_id', h.tema_id, 'seudonimo', h.seudonimo, 'color', h.color, 'tesis', h.tesis,
        'contenido', h.contenido, 'fuente_url', h.fuente_url, 'fijado', h.fijado, 'apoyos', h.apoyos, 'publicado_en', h.publicado_en,
        'mio', p_huella is not null and exists (select 1 from public.agora_apoyos a where a.hilo_id = h.id and a.huella = p_huella),
        'replicas', coalesce((select jsonb_agg(jsonb_build_object('id', r.id, 'tipo', r.tipo, 'seudonimo', r.seudonimo, 'color', r.color,
                                 'contenido', r.contenido, 'fuente_url', r.fuente_url, 'publicado_en', r.publicado_en) order by r.publicado_en)
                              from public.agora_replicas r where r.hilo_id = h.id and r.estado = 'publicado'), '[]'::jsonb)) as j
    from public.agora_hilos h
    where h.estado = 'publicado'
    order by h.fijado desc, h.publicado_en desc
    limit least(greatest(coalesce(p_limite, 80), 1), 200)
  ) x;
$$;

-- Un hilo nuevo: siempre «pendiente». Devuelve su id, o null si la cola de revisión está llena.
create or replace function public.agora_anota_hilo(p jsonb)
returns bigint
language plpgsql security definer set search_path = public
as $$
declare
  v_id bigint;
begin
  if (select count(*) from public.agora_hilos where estado = 'pendiente') >= 500 then
    return null;
  end if;
  insert into public.agora_hilos (postura, tema_id, seudonimo, color, tesis, contenido, fuente_url)
  values (p ->> 'postura', coalesce(nullif(p ->> 'tema_id', ''), 'general'), p ->> 'seudonimo', coalesce(nullif(p ->> 'color', ''), '#334155'),
          p ->> 'tesis', p ->> 'contenido', nullif(p ->> 'fuente_url', ''))
  returning id into v_id;
  return v_id;
end;
$$;

-- Una réplica nueva: siempre «pendiente», y solo a un hilo que ya está publicado.
create or replace function public.agora_anota_replica(p jsonb)
returns bigint
language plpgsql security definer set search_path = public
as $$
declare
  v_id bigint;
  v_hilo bigint := (p ->> 'hilo_id')::bigint;
begin
  if not exists (select 1 from public.agora_hilos where id = v_hilo and estado = 'publicado') then
    raise exception 'ese hilo no está publicado';
  end if;
  if (select count(*) from public.agora_replicas where estado = 'pendiente') >= 1000 then
    return null;
  end if;
  insert into public.agora_replicas (hilo_id, tipo, seudonimo, color, contenido, fuente_url)
  values (v_hilo, coalesce(nullif(p ->> 'tipo', ''), 'contrapunto'), p ->> 'seudonimo', coalesce(nullif(p ->> 'color', ''), '#334155'),
          p ->> 'contenido', nullif(p ->> 'fuente_url', ''))
  returning id into v_id;
  return v_id;
end;
$$;

-- El respaldo: uno por huella y por hilo publicado. p_quita lo retira. Devuelve el contador y si esa huella respalda.
create or replace function public.agora_apoya(p_hilo bigint, p_huella text, p_quita boolean default false)
returns jsonb
language plpgsql security definer set search_path = public
as $$
declare
  v_n integer;
begin
  if not exists (select 1 from public.agora_hilos where id = p_hilo and estado = 'publicado') then
    raise exception 'ese hilo no está publicado';
  end if;
  if coalesce(p_quita, false) then
    delete from public.agora_apoyos where hilo_id = p_hilo and huella = p_huella;
  else
    insert into public.agora_apoyos (hilo_id, huella) values (p_hilo, p_huella) on conflict do nothing;
  end if;
  select count(*) into v_n from public.agora_apoyos where hilo_id = p_hilo;
  update public.agora_hilos set apoyos = v_n where id = p_hilo and apoyos is distinct from v_n;
  return jsonb_build_object('apoyos', v_n, 'mio', exists (select 1 from public.agora_apoyos where hilo_id = p_hilo and huella = p_huella));
end;
$$;

-- El reporte ciudadano: de un hilo o de una réplica publicados. La misma huella no reporta dos veces lo mismo.
-- Devuelve true si el reporte es nuevo.
create or replace function public.agora_reporta(p_tipo text, p_id bigint, p_motivo text, p_detalle text, p_huella text)
returns boolean
language plpgsql security definer set search_path = public
as $$
declare
  v_id bigint;
begin
  if p_tipo = 'hilo' then
    if not exists (select 1 from public.agora_hilos where id = p_id and estado = 'publicado') then
      raise exception 'esa publicación no está en el muro';
    end if;
    insert into public.agora_reportes (hilo_id, motivo, detalle, huella)
    values (p_id, p_motivo, nullif(btrim(coalesce(p_detalle, '')), ''), p_huella)
    on conflict (hilo_id, huella) where hilo_id is not null do nothing returning id into v_id;
  elsif p_tipo = 'replica' then
    if not exists (select 1 from public.agora_replicas r join public.agora_hilos h on h.id = r.hilo_id
                    where r.id = p_id and r.estado = 'publicado' and h.estado = 'publicado') then
      raise exception 'esa réplica no está en el muro';
    end if;
    insert into public.agora_reportes (replica_id, motivo, detalle, huella)
    values (p_id, p_motivo, nullif(btrim(coalesce(p_detalle, '')), ''), p_huella)
    on conflict (replica_id, huella) where replica_id is not null do nothing returning id into v_id;
  else
    raise exception 'tipo de publicación desconocido';
  end if;
  return v_id is not null;
end;
$$;

-- En qué va lo que alguien envió: solo el estado de cada id, nunca el texto. Sirve para que el navegador de quien
-- publicó sepa si su envío sigue en revisión, ya salió o no se publicó.
create or replace function public.agora_estados(p_hilos bigint[], p_replicas bigint[])
returns jsonb
language sql stable security definer set search_path = public
as $$
  select jsonb_build_object(
    'hilos', coalesce((select jsonb_object_agg(id::text, estado) from public.agora_hilos where id = any ((coalesce(p_hilos, '{}'::bigint[]))[1:40])), '{}'::jsonb),
    'replicas', coalesce((select jsonb_object_agg(id::text, estado) from public.agora_replicas where id = any ((coalesce(p_replicas, '{}'::bigint[]))[1:40])), '{}'::jsonb));
$$;

revoke all on function public.agora_muro(integer, text), public.agora_anota_hilo(jsonb), public.agora_anota_replica(jsonb),
  public.agora_apoya(bigint, text, boolean), public.agora_reporta(text, bigint, text, text, text), public.agora_estados(bigint[], bigint[])
  from public, anon, authenticated;
grant execute on function public.agora_muro(integer, text), public.agora_anota_hilo(jsonb), public.agora_anota_replica(jsonb),
  public.agora_apoya(bigint, text, boolean), public.agora_reporta(text, bigint, text, text, text), public.agora_estados(bigint[], bigint[])
  to service_role;

-- ---------------------------------------------------------------------------------------------------------------
-- La hoja «Ágora» del panel: solo la administración con dos factores (es_admin()).

-- La cola: lo pendiente primero, luego lo demás; cada publicación con sus reportes sin atender.
create or replace function public.agora_cola()
returns jsonb
language plpgsql stable security definer set search_path = public
as $$
begin
  if not public.es_admin() then
    raise exception 'solo la administración ve la cola del Ágora';
  end if;
  return jsonb_build_object(
    'hilos', coalesce((select jsonb_agg(to_jsonb(x)) from (
        select h.*, (select count(*) from public.agora_reportes r where r.hilo_id = h.id and r.estado = 'nuevo') as reportes,
               (select count(*) from public.agora_replicas r where r.hilo_id = h.id and r.estado = 'publicado') as replicas
          from public.agora_hilos h order by (h.estado = 'pendiente') desc, h.fijado desc, h.creado_en desc limit 600) x), '[]'::jsonb),
    'replicas', coalesce((select jsonb_agg(to_jsonb(x)) from (
        select r.*, h.tesis as hilo_tesis, h.estado as hilo_estado,
               (select count(*) from public.agora_reportes p where p.replica_id = r.id and p.estado = 'nuevo') as reportes
          from public.agora_replicas r join public.agora_hilos h on h.id = r.hilo_id
         order by (r.estado = 'pendiente') desc, r.creado_en desc limit 1200) x), '[]'::jsonb),
    'reportes', coalesce((select jsonb_agg(jsonb_build_object('id', p.id, 'hilo_id', p.hilo_id, 'replica_id', p.replica_id, 'motivo', p.motivo,
                                           'detalle', p.detalle, 'estado', p.estado, 'creado_en', p.creado_en) order by p.creado_en desc)
                            from public.agora_reportes p where p.estado = 'nuevo'), '[]'::jsonb));
end;
$$;

-- El visto bueno humano: aprobar (publicado), rechazar u ocultar. Al decidir, los reportes de esa publicación quedan
-- atendidos; un hilo que deja de estar publicado deja de estar fijado.
create or replace function public.agora_modera(p_tipo text, p_id bigint, p_estado text, p_nota text default null)
returns jsonb
language plpgsql security definer set search_path = public
as $$
declare
  v jsonb;
  v_nota text := nullif(btrim(coalesce(p_nota, '')), '');
begin
  if not public.es_admin() then
    raise exception 'solo la administración modera el Ágora';
  end if;
  if p_estado is null or p_estado not in ('publicado', 'rechazado', 'oculto') then
    raise exception 'estado desconocido';
  end if;
  if p_tipo = 'hilo' then
    update public.agora_hilos
       set estado = p_estado, nota_admin = coalesce(v_nota, nota_admin), fijado = fijado and p_estado = 'publicado',
           publicado_en = case when p_estado = 'publicado' then coalesce(publicado_en, now()) else publicado_en end, actualizado_en = now()
     where id = p_id
    returning to_jsonb(agora_hilos.*) into v;
    if v is not null then
      update public.agora_reportes set estado = 'atendido' where hilo_id = p_id and estado = 'nuevo';
    end if;
  elsif p_tipo = 'replica' then
    update public.agora_replicas
       set estado = p_estado, nota_admin = coalesce(v_nota, nota_admin),
           publicado_en = case when p_estado = 'publicado' then coalesce(publicado_en, now()) else publicado_en end, actualizado_en = now()
     where id = p_id
    returning to_jsonb(agora_replicas.*) into v;
    if v is not null then
      update public.agora_reportes set estado = 'atendido' where replica_id = p_id and estado = 'nuevo';
    end if;
  else
    raise exception 'tipo de publicación desconocido';
  end if;
  if v is null then
    raise exception 'no existe esa publicación';
  end if;
  return v;
end;
$$;

-- Fijar un debate arriba del muro: solo uno publicado, y a lo más tres a la vez.
create or replace function public.agora_fija(p_id bigint, p_fijado boolean)
returns jsonb
language plpgsql security definer set search_path = public
as $$
declare
  v jsonb;
begin
  if not public.es_admin() then
    raise exception 'solo la administración fija un debate';
  end if;
  if coalesce(p_fijado, false) and (select count(*) from public.agora_hilos where fijado and id <> p_id) >= 3 then
    raise exception 'ya hay tres debates fijados: quita uno antes';
  end if;
  update public.agora_hilos set fijado = coalesce(p_fijado, false), actualizado_en = now()
   where id = p_id and estado = 'publicado'
  returning to_jsonb(agora_hilos.*) into v;
  if v is null then
    raise exception 'solo se fija un debate publicado';
  end if;
  return v;
end;
$$;

-- Un reporte que no amerita mover la publicación se marca como atendido.
create or replace function public.agora_reporte_atiende(p_id bigint)
returns boolean
language plpgsql security definer set search_path = public
as $$
begin
  if not public.es_admin() then
    raise exception 'solo la administración atiende los reportes';
  end if;
  update public.agora_reportes set estado = 'atendido' where id = p_id and estado = 'nuevo';
  if not found then
    raise exception 'no existe ese reporte, o ya estaba atendido';
  end if;
  perform public.anota_bitacora('ágora: reporte atendido', 'AG-R' || lpad(p_id::text, 5, '0'), '{}'::jsonb);
  return true;
end;
$$;

revoke all on function public.agora_cola(), public.agora_modera(text, bigint, text, text), public.agora_fija(bigint, boolean),
  public.agora_reporte_atiende(bigint) from public, anon;
grant execute on function public.agora_cola(), public.agora_modera(text, bigint, text, text), public.agora_fija(bigint, boolean),
  public.agora_reporte_atiende(bigint) to authenticated;

-- El control interno: cada decisión de moderación queda anotada sola (sin el texto de la publicación).
create or replace function public.agora_a_bitacora() returns trigger
language plpgsql security definer set search_path = public
as $$
declare
  v_obj text := case when tg_table_name = 'agora_hilos' then 'AG-H' else 'AG-P' end || lpad(new.id::text, 5, '0');
begin
  if new.estado is distinct from old.estado then
    perform public.anota_bitacora('ágora: ' || new.estado, v_obj,
      jsonb_strip_nulls(jsonb_build_object('antes', old.estado, 'con_nota', case when new.nota_admin is not null then true end)));
  end if;
  if tg_table_name = 'agora_hilos' and new.estado = old.estado and (to_jsonb(new) -> 'fijado') is distinct from (to_jsonb(old) -> 'fijado') then
    perform public.anota_bitacora(case when (to_jsonb(new) ->> 'fijado')::boolean then 'ágora: fijó un debate' else 'ágora: quitó el fijado' end, v_obj, '{}'::jsonb);
  end if;
  return new;
end;
$$;
revoke all on function public.agora_a_bitacora() from public, anon, authenticated;
create trigger agora_hilos_bitacora after update on public.agora_hilos
  for each row execute function public.agora_a_bitacora();
create trigger agora_replicas_bitacora after update on public.agora_replicas
  for each row execute function public.agora_a_bitacora();

-- Conservación: lo rechazado, lo oculto y los reportes atendidos no se quedan para siempre.
create or replace function public.agora_conservacion() returns trigger
language plpgsql security definer set search_path = public
as $$
begin
  delete from public.agora_hilos where estado in ('rechazado', 'oculto') and actualizado_en < now() - interval '6 months';
  delete from public.agora_replicas where estado in ('rechazado', 'oculto') and actualizado_en < now() - interval '6 months';
  delete from public.agora_reportes where estado = 'atendido' and creado_en < now() - interval '6 months';
  return null;
end;
$$;
revoke all on function public.agora_conservacion() from public, anon, authenticated;
create trigger agora_conservacion after insert on public.agora_hilos
  for each statement execute function public.agora_conservacion();
