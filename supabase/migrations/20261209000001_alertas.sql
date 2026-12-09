-- Ronda 72 (09-12-2026): las alertas por correo, con doble confirmación y baja en un clic, y el resumen diario para
-- la administración.
--
--   * suscriptores_alertas: lo único que se guarda de quien se suscribe es su correo, los temas que eligió
--     (noticiero, auditorias, antilavado, fiscal), una llave al azar (token_baja) que sirve para confirmar y para
--     darse de baja sin iniciar sesión, si ya confirmó (activo) y cuándo se anotó. Sin nombre, sin la huella de la
--     conexión y sin historial de lo que abre.
--   * Nadie lee la tabla desde la página: sin políticas y sin permisos para anon ni authenticated. Solo la llave de
--     servicio, desde la función «alertas», y solo por estas funciones.
--   * Doble confirmación: una suscripción nace inactiva y solo se activa cuando su dueño abre la liga que le llegó
--     al correo. Así nadie suscribe a otra persona. La que no se confirma en 7 días se borra.
--   * Baja en un clic: la liga de baja borra el renglón entero. No queda el correo «desactivado».
--   * alertas_conteo(): la administración (es_admin(), dos factores) ve cuántas hay, nunca los correos.
--   * pendientes_admin(): cuántos borradores hay en «Redacción» y cuántas publicaciones esperan en «Ágora». Solo
--     conteos: nunca el texto de un tercero. Lo usa el resumen diario.

create table public.suscriptores_alertas (
  correo      text primary key check (correo = lower(correo) and char_length(correo) between 6 and 254
                                      and correo ~ '^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)+$'),
  temas       text[] not null check (cardinality(temas) between 1 and 4
                                      and temas <@ array['noticiero', 'auditorias', 'antilavado', 'fiscal']::text[]),
  token_baja  text not null unique check (token_baja ~ '^[0-9a-f]{48}$'),
  activo      boolean not null default false,
  creado_en   timestamptz not null default now()
);

alter table public.suscriptores_alertas enable row level security;
revoke all on public.suscriptores_alertas from public, anon, authenticated;

-- Alta: devuelve qué pasó y, si hay que mandar el correo de confirmación, su llave.
--   nueva    se anotó (inactiva): hay que mandar la confirmación.
--   reenvio  ya estaba sin confirmar: se actualizan sus temas y su llave, y se vuelve a mandar.
--   espera   ya estaba sin confirmar y se le mandó hace menos de 10 minutos: no se manda otra.
--   activa   ya estaba confirmada: se actualizan sus temas y no se manda nada.
create or replace function public.alertas_alta(p_correo text, p_temas text[])
returns jsonb
language plpgsql security definer set search_path = public, extensions
as $$
declare
  v_c text := lower(btrim(coalesce(p_correo, '')));
  v_t text[] := (select array_agg(distinct x order by x) from unnest(coalesce(p_temas, '{}')) x);
  v_tok text := encode(gen_random_bytes(24), 'hex');
  f public.suscriptores_alertas;
begin
  delete from public.suscriptores_alertas where not activo and creado_en < now() - interval '7 days';
  select * into f from public.suscriptores_alertas where correo = v_c;
  if not found then
    insert into public.suscriptores_alertas (correo, temas, token_baja) values (v_c, v_t, v_tok);
    return jsonb_build_object('estado', 'nueva', 'token', v_tok);
  end if;
  if f.activo then
    update public.suscriptores_alertas set temas = v_t where correo = v_c;
    return jsonb_build_object('estado', 'activa');
  end if;
  if f.creado_en > now() - interval '10 minutes' then
    return jsonb_build_object('estado', 'espera');
  end if;
  update public.suscriptores_alertas set temas = v_t, token_baja = v_tok, creado_en = now() where correo = v_c;
  return jsonb_build_object('estado', 'reenvio', 'token', v_tok);
end;
$$;

-- Confirmar: solo con la llave que llegó al correo. Devuelve true si quedó activa (o ya lo estaba).
create or replace function public.alertas_confirma(p_token text)
returns boolean
language plpgsql security definer set search_path = public
as $$
begin
  if p_token is null or p_token !~ '^[0-9a-f]{48}$' then
    return false;
  end if;
  update public.suscriptores_alertas set activo = true
   where token_baja = p_token and (activo or creado_en > now() - interval '7 days');
  return found;
end;
$$;

-- Baja en un clic: borra el renglón. Devuelve true si existía.
create or replace function public.alertas_baja(p_token text)
returns boolean
language plpgsql security definer set search_path = public
as $$
begin
  if p_token is null or p_token !~ '^[0-9a-f]{48}$' then
    return false;
  end if;
  delete from public.suscriptores_alertas where token_baja = p_token;
  return found;
end;
$$;

revoke all on function public.alertas_alta(text, text[]), public.alertas_confirma(text), public.alertas_baja(text) from public, anon, authenticated;
grant execute on function public.alertas_alta(text, text[]), public.alertas_confirma(text), public.alertas_baja(text) to service_role;

-- La administración ve cuántas suscripciones hay, nunca los correos.
create or replace function public.alertas_conteo()
returns jsonb
language plpgsql stable security definer set search_path = public
as $$
begin
  if not public.es_admin() then
    raise exception 'solo la administración ve el conteo de las alertas';
  end if;
  return jsonb_build_object(
    'activas', (select count(*) from public.suscriptores_alertas where activo),
    'por_confirmar', (select count(*) from public.suscriptores_alertas where not activo),
    'temas', (select coalesce(jsonb_object_agg(t, n), '{}'::jsonb)
                from (select t, count(*) as n from public.suscriptores_alertas s, unnest(s.temas) t where s.activo group by t) x));
end;
$$;
revoke all on function public.alertas_conteo() from public, anon;
grant execute on function public.alertas_conteo() to authenticated;

-- El resumen diario: solo cuántos, nunca qué dicen.
create or replace function public.pendientes_admin()
returns jsonb
language sql stable security definer set search_path = public
as $$
  select jsonb_build_object(
    'redaccion', (select count(*) from public.noticiero_notas where estado = 'borrador'),
    'agora', (select count(*) from public.agora_hilos where estado = 'pendiente')
           + (select count(*) from public.agora_replicas where estado = 'pendiente'));
$$;
revoke all on function public.pendientes_admin() from public, anon, authenticated;
grant execute on function public.pendientes_admin() to service_role;
