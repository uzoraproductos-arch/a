-- Ronda 104 (19-12-2026): la hoja privada «Tesorería» del panel de la administración.
--
-- El registro operativo de los gastos y los ingresos de la plataforma, para entregar reportes limpios a quien lleva la
-- contabilidad. Es un control de gestión: no es la contabilidad, ni una declaración, ni decide qué es deducible.
--
--   * tesoreria_movimientos: un renglón por gasto o por ingreso, con las mismas columnas y en el mismo orden del
--     archivo CSV que la administración lleva en su equipo (movimientos_AAAA.csv). La lista de columnas y de valores
--     permitidos vive también en TESORERIA de herramientas/acceso.py: herramientas/prueba_tesoreria.py detiene la
--     revisión si las dos dejan de decir lo mismo.
--   * Solo la administración con dos factores (es_admin(), sesión aal2) lee o escribe. El público y una cuenta común
--     no tienen permiso ni política: no ven un renglón, un conteo ni una suma. Ninguna función pública la toca.
--   * Ningún movimiento vive en el repositorio ni en una página pública: solo en esta tabla.
--   * tesoreria_cobros(): lectura de solo consulta de los cobros que Mercado Pago aprobó (pagos_mp), como referencia
--     para cruzarlos con los ingresos. Devuelve la fecha, el producto, el flujo, el monto y si fue de prueba: nunca la
--     cuenta, el correo ni el identificador del pago. No escribe nada.
--   * Cada alta, cambio y baja queda en la Bitácora, sin montos, proveedores ni conceptos: solo el acto y cuántos.

create table public.tesoreria_movimientos (
  id                uuid primary key default gen_random_uuid(),
  fecha             date not null check (fecha between date '2020-01-01' and date '2100-12-31'),
  tipo              text not null check (tipo in ('gasto', 'ingreso')),
  categoria         text not null default '' check (char_length(categoria) <= 80),
  proveedor_cliente text not null default '' check (char_length(proveedor_cliente) <= 160),
  concepto          text not null default '' check (char_length(concepto) <= 300),
  moneda            text not null default 'MXN' check (moneda in ('USD', 'MXN')),
  monto_original    numeric(14, 2) not null default 0 check (monto_original >= 0),
  tipo_cambio       numeric(12, 6) not null default 1 check (tipo_cambio > 0),
  subtotal_mxn      numeric(14, 2) not null default 0 check (subtotal_mxn >= 0),
  iva_mxn           numeric(14, 2) not null default 0 check (iva_mxn >= 0),
  total_mxn         numeric(14, 2) not null default 0 check (total_mxn >= 0),
  comprobante       text not null default 'PENDIENTE' check (comprobante in ('CFDI', 'INVOICE_EXTRANJERO', 'RECIBO_SIN_RFC', 'PENDIENTE')),
  deducible_isr     text not null default 'REVISAR' check (deducible_isr in ('SI', 'NO', 'REVISAR')),
  acreditable_iva   text not null default 'NO' check (acreditable_iva in ('SI', 'NO')),
  medio_pago        text not null default '' check (char_length(medio_pago) <= 80),
  folio_o_archivo   text not null default '' check (char_length(folio_o_archivo) <= 200),
  estatus           text not null default 'ESTIMADO' check (estatus in ('ESTIMADO', 'CONFIRMADO')),
  notas             text not null default '' check (char_length(notas) <= 1000),
  creado_en         timestamptz not null default now(),
  -- Un movimiento en pesos no lleva tipo de cambio.
  constraint tesoreria_mxn_sin_cambio check (moneda <> 'MXN' or tipo_cambio = 1)
);
create index tesoreria_por_fecha on public.tesoreria_movimientos (fecha desc, creado_en desc);

comment on table public.tesoreria_movimientos is
  'Ronda 104: gastos e ingresos de la plataforma. Solo la administración con dos factores (es_admin()).';

alter table public.tesoreria_movimientos enable row level security;
create policy "solo la administración lleva la tesorería" on public.tesoreria_movimientos
  for all using (public.es_admin()) with check (public.es_admin());
-- La política es el candado; los permisos, el segundo: el público (anon) no tiene ninguno.
revoke all on public.tesoreria_movimientos from public, anon, authenticated;
grant select, insert, update, delete on public.tesoreria_movimientos to authenticated;

-- La Bitácora: el acto y cuántos renglones, nunca un monto, un proveedor ni un concepto.
create or replace function public.tesoreria_a_bitacora() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  v_n integer;
begin
  if tg_op = 'INSERT' then
    select count(*) into v_n from nuevos;
  elsif tg_op = 'UPDATE' then
    select count(*) into v_n from nuevos;
  else
    select count(*) into v_n from viejos;
  end if;
  if v_n > 0 then
    perform public.anota_bitacora(
      case tg_op when 'INSERT' then 'tesorería: alta' when 'UPDATE' then 'tesorería: cambio' else 'tesorería: baja' end,
      'Tesorería', jsonb_build_object('movimientos', v_n));
  end if;
  return null;
end;
$$;
revoke all on function public.tesoreria_a_bitacora() from public, anon, authenticated;
create trigger tesoreria_alta_bitacora after insert on public.tesoreria_movimientos
  referencing new table as nuevos for each statement execute function public.tesoreria_a_bitacora();
create trigger tesoreria_cambio_bitacora after update on public.tesoreria_movimientos
  referencing new table as nuevos for each statement execute function public.tesoreria_a_bitacora();
create trigger tesoreria_baja_bitacora after delete on public.tesoreria_movimientos
  referencing old table as viejos for each statement execute function public.tesoreria_a_bitacora();

-- Los cobros aprobados de Mercado Pago, de solo consulta. «Aprobado» es el estado que devuelve Mercado Pago y que
-- mp-webhook guarda tal cual; solo cuentan los que además acreditaron tokens (el monto exacto del catálogo, en MXN).
create or replace function public.tesoreria_cobros(p_anio integer default null)
returns table (fecha date, producto_id text, tipo_flujo text, monto_mxn numeric, modo_prueba boolean)
language plpgsql stable security definer set search_path = public as $$
begin
  if not public.es_admin() then
    raise exception 'solo la administración consulta los cobros';
  end if;
  return query
    select (p.actualizado_en at time zone 'America/Mexico_City')::date, p.producto_id, p.tipo_flujo, p.monto_mxn, p.modo_prueba
      from public.pagos_mp p
     where p.estado = 'approved' and p.tokens_acreditados > 0
       and (p_anio is null or extract(year from p.actualizado_en at time zone 'America/Mexico_City') = p_anio)
     order by p.actualizado_en desc
     limit 2000;
end;
$$;
revoke all on function public.tesoreria_cobros(integer) from public, anon;
grant execute on function public.tesoreria_cobros(integer) to authenticated;
