-- Ronda 50 (28-11-2026): la Mesa de Redacción Verificada del Noticiero.
--
-- La función «noticiero-agente» lee cada día los feeds RSS públicos de seis medios (solo titular, liga, fecha y un
-- extracto corto: nunca el artículo), se queda con lo que toca al dinero público y arma, con el agente lector y su
-- candado de cifras, el BORRADOR de una nota de verificación. La administración lo revisa, lo edita y solo ella lo
-- publica: «Lo último, verificado» de noticias-relevantes.html lee de aquí las notas publicadas.
--
--   * noticiero_notas: la nota (titulo, resumen, qué circuló, qué dicen los documentos, qué falta), su medio y su
--     liga de origen, su tema, la pregunta para el Auditor, las fuentes de la plataforma que usó y su estado:
--     borrador, publicada, archivada o descartada.
--   * Visto bueno humano: toda nota nace «borrador». Solo noticiero_estado(), con es_admin() (dos factores), la
--     publica, y cada cambio de estado queda en la Bitácora.
--   * Cero cifras sin documento: cifras_ok dice si la nota pasó el candado (las cifras de «qué dicen los documentos»
--     están en la base publicada; las demás, ahí o en el titular y el extracto del medio). La tabla misma rechaza una
--     nota publicada sin cifras_ok. Al editar, la función vuelve a pasar el candado contra las cifras guardadas
--     (evidencia_cifras y origen_cifras): un texto editado con una cifra nueva no se puede publicar.
--   * El público solo lee las notas publicadas, y de ellas solo las columnas de la nota: ni el extracto del medio, ni
--     las cifras del candado, ni el modelo. No escribe, cambia ni borra.
--   * Conservación: una nota descartada se borra a los 6 meses.

create table public.noticiero_notas (
  id               bigint generated always as identity primary key,
  slug             text not null unique check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$' and char_length(slug) between 3 and 90),
  estado           text not null default 'borrador' check (estado in ('borrador', 'publicada', 'archivada', 'descartada')),
  titulo           text not null check (char_length(titulo) between 4 and 200),
  resumen          text check (resumen is null or char_length(resumen) <= 600),
  que_circulo      text check (que_circulo is null or char_length(que_circulo) <= 1200),
  que_dicen_docs   text check (que_dicen_docs is null or char_length(que_dicen_docs) <= 2000),
  que_falta        text check (que_falta is null or char_length(que_falta) <= 1200),
  medio_origen     text not null check (char_length(medio_origen) between 2 and 60),
  url_origen       text check (url_origen is null or (url_origen ~ '^https://[^\s<>"'']+$' and char_length(url_origen) <= 500)),
  fecha_origen     timestamptz,
  tema             text check (tema is null or tema in ('sat', 'deuda', 'contratos', 'corrupcion', 'inversion', 'finanzas')),
  pregunta_auditor text check (pregunta_auditor is null or char_length(pregunta_auditor) <= 300),
  fuentes          jsonb not null default '[]'::jsonb check (jsonb_typeof(fuentes) = 'array'),
  verificada       boolean not null default false,
  cifras_ok        boolean not null default false,
  cifras_sueltas   jsonb not null default '[]'::jsonb check (jsonb_typeof(cifras_sueltas) = 'array'),
  evidencia_cifras jsonb not null default '[]'::jsonb check (jsonb_typeof(evidencia_cifras) = 'array'),
  origen_cifras    jsonb not null default '[]'::jsonb check (jsonb_typeof(origen_cifras) = 'array'),
  extracto_origen  text check (extracto_origen is null or char_length(extracto_origen) <= 300),
  origen           text not null default 'radar' check (origen in ('radar', 'manual')),
  modelo           text check (modelo is null or char_length(modelo) <= 80),
  creada_en        timestamptz not null default now(),
  actualizada_en   timestamptz not null default now(),
  publicada_en     timestamptz,
  constraint noticiero_publicada_con_candado check (estado <> 'publicada' or (cifras_ok and publicada_en is not null)),
  constraint noticiero_verificada_con_candado check (not verificada or cifras_ok)
);
create unique index noticiero_notas_url on public.noticiero_notas (url_origen) where url_origen is not null;
create index noticiero_notas_estado on public.noticiero_notas (estado, publicada_en desc, creada_en desc);

alter table public.noticiero_notas enable row level security;
create policy "el público lee las notas publicadas" on public.noticiero_notas
  for select to anon, authenticated using (estado = 'publicada');
revoke all on public.noticiero_notas from anon, authenticated;
grant select (id, slug, estado, titulo, resumen, que_circulo, que_dicen_docs, que_falta, medio_origen, url_origen, fecha_origen,
              tema, pregunta_auditor, fuentes, verificada, publicada_en)
  on public.noticiero_notas to anon, authenticated;

-- La función «noticiero-agente» guarda con esto (solo la llave de servicio). Devuelve el id, o null si esa liga ya
-- estaba (la misma nota no entra dos veces). p_quien es el correo de la administración cuando la nota la pidió ella.
create or replace function public.noticiero_anota(p jsonb, p_quien text default null)
returns bigint
language plpgsql security definer set search_path = public
as $$
declare
  v_id bigint;
  v_estado text := case when p ->> 'estado' = 'descartada' then 'descartada' else 'borrador' end;
  v_ok boolean := coalesce((p ->> 'cifras_ok')::boolean, false);
begin
  insert into public.noticiero_notas (slug, estado, titulo, resumen, que_circulo, que_dicen_docs, que_falta, medio_origen, url_origen,
      fecha_origen, tema, pregunta_auditor, fuentes, verificada, cifras_ok, cifras_sueltas, evidencia_cifras, origen_cifras,
      extracto_origen, origen, modelo)
  values (p ->> 'slug', v_estado, p ->> 'titulo', nullif(p ->> 'resumen', ''), nullif(p ->> 'que_circulo', ''), nullif(p ->> 'que_dicen_docs', ''),
      nullif(p ->> 'que_falta', ''), p ->> 'medio_origen', nullif(p ->> 'url_origen', ''), (p ->> 'fecha_origen')::timestamptz,
      nullif(p ->> 'tema', ''), nullif(p ->> 'pregunta_auditor', ''), coalesce(p -> 'fuentes', '[]'::jsonb),
      v_ok and coalesce((p ->> 'verificada')::boolean, false), v_ok, coalesce(p -> 'cifras_sueltas', '[]'::jsonb),
      coalesce(p -> 'evidencia_cifras', '[]'::jsonb), coalesce(p -> 'origen_cifras', '[]'::jsonb),
      nullif(left(p ->> 'extracto_origen', 300), ''), case when p ->> 'origen' = 'manual' then 'manual' else 'radar' end, p ->> 'modelo')
  on conflict (url_origen) where url_origen is not null do nothing
  returning id into v_id;
  if v_id is not null and p_quien is not null then
    insert into public.bitacora_admin (quien, accion, objeto, detalle)
      values (left(p_quien, 120), 'noticiero: verificó una nota', 'NT-' || lpad(v_id::text, 5, '0'), jsonb_build_object('medio', p ->> 'medio_origen'));
  end if;
  return v_id;
end;
$$;

-- La edición desde el panel pasa por la función (que vuelve a pasar el candado de cifras) y llega aquí con la llave
-- de servicio. Una nota publicada que deja de pasar el candado vuelve sola a borrador.
create or replace function public.noticiero_guarda(p_id bigint, p jsonb, p_cifras_ok boolean, p_sueltas jsonb, p_quien text)
returns public.noticiero_notas
language plpgsql security definer set search_path = public
as $$
declare
  f public.noticiero_notas;
begin
  update public.noticiero_notas set
      titulo = coalesce(nullif(p ->> 'titulo', ''), titulo),
      resumen = case when p ? 'resumen' then nullif(p ->> 'resumen', '') else resumen end,
      que_circulo = case when p ? 'que_circulo' then nullif(p ->> 'que_circulo', '') else que_circulo end,
      que_dicen_docs = case when p ? 'que_dicen_docs' then nullif(p ->> 'que_dicen_docs', '') else que_dicen_docs end,
      que_falta = case when p ? 'que_falta' then nullif(p ->> 'que_falta', '') else que_falta end,
      pregunta_auditor = case when p ? 'pregunta_auditor' then nullif(p ->> 'pregunta_auditor', '') else pregunta_auditor end,
      tema = case when p ? 'tema' then nullif(p ->> 'tema', '') else tema end,
      cifras_ok = coalesce(p_cifras_ok, false),
      cifras_sueltas = coalesce(p_sueltas, '[]'::jsonb),
      verificada = verificada and coalesce(p_cifras_ok, false),
      estado = case when estado = 'publicada' and not coalesce(p_cifras_ok, false) then 'borrador' else estado end,
      actualizada_en = now()
   where id = p_id
  returning * into f;
  if not found then
    raise exception 'no existe esa nota';
  end if;
  insert into public.bitacora_admin (quien, accion, objeto, detalle)
    values (left(coalesce(p_quien, 'sistema'), 120), 'noticiero: editó', 'NT-' || lpad(f.id::text, 5, '0'),
            jsonb_build_object('pasa_el_candado', f.cifras_ok, 'estado', f.estado));
  return f;
end;
$$;
revoke all on function public.noticiero_anota(jsonb, text), public.noticiero_guarda(bigint, jsonb, boolean, jsonb, text) from public, anon, authenticated;
grant execute on function public.noticiero_anota(jsonb, text), public.noticiero_guarda(bigint, jsonb, boolean, jsonb, text) to service_role;

-- La hoja «Redacción» del panel.
create or replace function public.noticiero_lista()
returns setof public.noticiero_notas
language plpgsql stable security definer set search_path = public
as $$
begin
  if not public.es_admin() then
    raise exception 'solo la administración ve la mesa de redacción';
  end if;
  return query select * from public.noticiero_notas
    order by (estado = 'borrador') desc, coalesce(publicada_en, creada_en) desc limit 600;
end;
$$;

-- El visto bueno humano: solo la administración, con dos factores, publica, archiva o descarta.
create or replace function public.noticiero_estado(p_id bigint, p_estado text)
returns public.noticiero_notas
language plpgsql security definer set search_path = public
as $$
declare
  f public.noticiero_notas;
begin
  if not public.es_admin() then
    raise exception 'solo la administración cambia el estado de una nota';
  end if;
  select * into f from public.noticiero_notas where id = p_id for update;
  if not found then
    raise exception 'no existe esa nota';
  end if;
  if p_estado = 'publicada' and not f.cifras_ok then
    raise exception 'esta nota trae cifras sin documento: corrígela antes de publicarla';
  end if;
  update public.noticiero_notas
     set estado = p_estado, actualizada_en = now(),
         publicada_en = case when p_estado = 'publicada' then coalesce(publicada_en, now()) else publicada_en end
   where id = p_id
  returning * into f;
  return f;
end;
$$;
revoke all on function public.noticiero_lista(), public.noticiero_estado(bigint, text) from public, anon;
grant execute on function public.noticiero_lista(), public.noticiero_estado(bigint, text) to authenticated;

-- El control interno: cada cambio de estado queda anotado solo, con quién lo hizo.
create or replace function public.noticiero_a_bitacora() returns trigger
language plpgsql security definer set search_path = public
as $$
begin
  if new.estado is distinct from old.estado then
    perform public.anota_bitacora('noticiero: ' || new.estado, 'NT-' || lpad(new.id::text, 5, '0'),
      jsonb_build_object('antes', old.estado, 'medio', new.medio_origen));
  end if;
  return new;
end;
$$;
revoke all on function public.noticiero_a_bitacora() from public, anon, authenticated;
create trigger noticiero_bitacora after update on public.noticiero_notas
  for each row execute function public.noticiero_a_bitacora();

-- Conservación: lo descartado no se queda para siempre.
create or replace function public.noticiero_conservacion() returns trigger
language plpgsql security definer set search_path = public
as $$
begin
  delete from public.noticiero_notas where estado = 'descartada' and actualizada_en < now() - interval '6 months';
  return null;
end;
$$;
revoke all on function public.noticiero_conservacion() from public, anon, authenticated;
create trigger noticiero_conservacion after insert on public.noticiero_notas
  for each statement execute function public.noticiero_conservacion();
