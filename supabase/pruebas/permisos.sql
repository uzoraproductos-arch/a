-- Prueba de permisos de la migración: cada renglón dice qué se espera y
-- detiene todo si no se cumple. Corre con herramientas/prueba_base_datos.py.
\set ON_ERROR_STOP on

-- Dos personas y una administradora.
insert into auth.users values
  ('00000000-0000-0000-0000-00000000000a', 'a@ejemplo.mx'),
  ('00000000-0000-0000-0000-00000000000b', 'b@ejemplo.mx'),
  ('00000000-0000-0000-0000-0000000000ad', 'admin@ejemplo.mx');
insert into public.administradores values ('00000000-0000-0000-0000-0000000000ad', 'Moderación');

create function pg_temp.debe_fallar(sql text, que text) returns void language plpgsql as $$
begin
  begin
    execute sql;
  exception when others then
    raise notice 'OK  (rechazado) %', que;
    return;
  end;
  raise exception 'FALLA: se permitió %', que;
end $$;
create function pg_temp.igual(v bigint, esperado bigint, que text) returns void language plpgsql as $$
begin
  if v is distinct from esperado then raise exception 'FALLA: % = %, se esperaba %', que, v, esperado; end if;
  raise notice 'OK  % = %', que, v;
end $$;
grant execute on function pg_temp.debe_fallar(text, text), pg_temp.igual(bigint, bigint, text) to anon, authenticated;

-- 0. El doble factor (20261119000001_doble_factor.sql): la administración que
-- entró con un solo paso (aal1) no es administración.
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set request.jwt.claims = '{"aal":"aal1"}';
select pg_temp.igual((select count(*) from public.administradores), 0, 'administración con un solo factor ve la tabla de administración');
select pg_temp.igual(public.es_admin()::int, 0, 'es_admin() con un solo factor');
set request.jwt.claims = '{}';
select pg_temp.igual(public.es_admin()::int, 0, 'es_admin() sin nivel de sesión');
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.igual(public.es_admin()::int, 1, 'es_admin() con dos factores');
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.igual(public.es_admin()::int, 0, 'una persona sin alta, aun con dos factores');
reset request.jwt.claim.sub;
reset role;
-- De aquí en adelante, todas las sesiones son de dos factores.

-- 1. La función (llave de servicio) guarda envíos y preguntas.
set role service_role;
insert into public.envios (tipo, asunto, texto, pagina, estado) values
  ('errata', 'Cifra del PEF', 'La cifra del anexo no coincide con el DOF.', 'numeros-gasto-publico.html', 'publicado'),
  ('solicitud', 'Investigar contrato', 'Quiero que revisen el contrato de la obra.', null, 'nuevo');
insert into public.preguntas_bot (pregunta, motivo, version) values ('¿cuánto costó la barda?', 'sin', '20261024r'), ('¿Cuánto  costó la barda?', 'sin', '20261024r');
insert into public.preguntas_bot (pregunta, motivo, version, modo, modo_toca) values ('¿es cierto lo del contrato?', 'sin', '20261116e', 'ciudadano', 'periodista');
select pg_temp.debe_fallar($$insert into public.preguntas_bot (pregunta, motivo, version, modo) values ('¿y esto?', 'sin', '20261116e', 'chismoso')$$, 'una pregunta con un modo que no existe');
select pg_temp.debe_fallar($$insert into public.envios (tipo, asunto, texto, correo) values ('tema','Hola','Texto suficiente aquí','x@y.mx')$$, 'un correo sin aceptar el aviso de privacidad');
select pg_temp.debe_fallar($$insert into public.envios (tipo, asunto, texto, pagina) values ('tema','Hola','Texto suficiente aquí','https://otro.sitio/x')$$, 'una página que no es de la plataforma');
select pg_temp.debe_fallar($$insert into public.consultas_ia (pregunta, fichas, version, verificada, rechazo) values ('x?', '{1}', '20261024r', true, 'formato')$$, 'una consulta verificada y rechazada a la vez');
-- Ronda 42: el agente lector.
insert into public.consultas_ia (pregunta, version, agente, herramientas, datos, rondas, verificada) values ('¿cuál es el tope del RESICO?', '20261128e', true, '{consultar_dato_fiscal,consultar_pendientes}', '{resico-pf-tope-2026}', 1, true);
insert into public.consultas_ia (pregunta, fichas, version, agente, rondas) values ('¿y el Tren Maya?', '{1,2,3,4,5,6,7,8,9,10,11,12,13,14}', '20261128e', true, 3);
select pg_temp.debe_fallar($$insert into public.consultas_ia (pregunta, version) values ('¿sin fichas y sin agente?', '20261128e')$$, 'una consulta sin fichas que no es del agente');
select pg_temp.debe_fallar($$insert into public.consultas_ia (pregunta, fichas, version, herramientas) values ('¿herramientas sin agente?', '{1}', '20261128e', '{buscar_fichas}')$$, 'una consulta con herramientas que no es del agente');
select pg_temp.debe_fallar($$insert into public.consultas_ia (pregunta, version, agente, herramientas) values ('¿otra herramienta?', '20261128e', true, '{navegar_internet}')$$, 'una herramienta que el agente no tiene');
select pg_temp.debe_fallar($$insert into public.consultas_ia (pregunta, version, agente, rondas) values ('¿cuatro rondas?', '20261128e', true, 4)$$, 'un agente con más de tres rondas');
insert into public.busquedas_web (clave, nombre, enlaces, vence) values ('fulana perez', 'Fulana Pérez', '[]', now() + interval '1 day');
select pg_temp.debe_fallar($$insert into public.busquedas_web (clave, nombre, enlaces, vence) values ('<script>', 'Fulana Pérez', '[]', now())$$, 'una búsqueda con la clave mal escrita');
select pg_temp.debe_fallar($$insert into public.busquedas_web (clave, nombre, enlaces, vence) values ('fulana perez', 'Fulana Pérez', '{"texto": "redactado"}', now())$$, 'una búsqueda que guarda texto en vez de enlaces');
reset role;

-- 2. El público (anon): no lee lo privado ni escribe directo.
set role anon;
select pg_temp.igual((select count(*) from public.envios), 0, 'envíos que ve el público');
select pg_temp.igual((select count(*) from public.envios_publicos), 1, 'erratas publicadas que ve el público');
select pg_temp.igual((select count(*) from public.preguntas_bot), 0, 'preguntas del bot que ve el público');
select pg_temp.debe_fallar($$select * from public.preguntas_por_modo$$, 'que el público lea el registro por modo');
select pg_temp.igual((select count(*) from public.donaciones), 0, 'donaciones (públicas, aún vacías)');
select pg_temp.debe_fallar($$insert into public.envios (tipo, asunto, texto) values ('tema','Directo','Sin pasar por la función')$$, 'que el público escriba directo en envíos');
select pg_temp.debe_fallar($$insert into public.donaciones (monto, comprobante) values (100, 'falso')$$, 'que el público invente una donación');
select pg_temp.debe_fallar($$insert into public.portales_cache (fuente, url, clave, sha256, cuerpo, bytes, vence) values ('banxico-sie','https://x','k',repeat('a',64),'{}',2,now())$$, 'que el público altere la copia de un portal');
select pg_temp.debe_fallar($$select public.limite_ok('h','r',1,60)$$, 'que el público use el límite por minuto');
select pg_temp.igual((select count(*) from public.busquedas_web), 1, 'búsquedas en internet que ve el público');
select pg_temp.debe_fallar($$insert into public.busquedas_web (clave, nombre, enlaces, vence) values ('falsa busca', 'Falsa Busca', '[]', now())$$, 'que el público plante una búsqueda');
select pg_temp.debe_fallar($$insert into public.foro_hilos (titulo) values ('Sin cuenta no se puede')$$, 'abrir un hilo sin cuenta');
reset role;

-- 3. Una persona con cuenta: su perfil, sus alertas, el foro.
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
insert into public.perfiles (user_id, seudonimo, entidad) values ('00000000-0000-0000-0000-00000000000a', 'Vecina de Puebla', 'PUE');
insert into public.alertas (ente) values ('estado:pue'), ('federal:pemex');
insert into public.foro_hilos (titulo) values ('¿Alguien revisó el Ramo 33 de mi municipio?');
select pg_temp.debe_fallar($$insert into public.foro_hilos (titulo, aprobado) values ('Me apruebo sola', true)$$, 'que alguien apruebe su propio hilo');
select pg_temp.debe_fallar($$insert into public.perfiles (user_id, seudonimo) values ('00000000-0000-0000-0000-00000000000b', 'Suplantación')$$, 'crear el perfil de otra persona');
select pg_temp.debe_fallar($$insert into public.alertas (ente) values ('estado:<script>')$$, 'una alerta con un ente mal escrito');
select pg_temp.igual((select count(*) from public.foro_hilos), 1, 'hilos que ve su autora (sin aprobar)');
select pg_temp.igual((select count(*) from public.envios), 0, 'envíos que ve una persona común');
select pg_temp.igual((select count(*) from public.consultas_ia), 0, 'consultas de IA que ve una persona común');

set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000b';
select pg_temp.igual((select count(*) from public.perfiles), 0, 'perfiles ajenos que ve otra persona');
select pg_temp.igual((select count(*) from public.alertas), 0, 'alertas ajenas que ve otra persona');
select pg_temp.igual((select count(*) from public.foro_hilos), 0, 'hilos sin aprobar que ve otra persona');
update public.envios set estado = 'publicado';
select pg_temp.igual((select count(*) from public.envios_publicos), 1, 'erratas publicadas tras un intento de publicar sin permiso');

-- 4. La administradora modera.
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.igual((select count(*) from public.envios), 2, 'envíos que ve la administración');
update public.foro_hilos set aprobado = true;
update public.envios set estado = 'en_revision', respuesta = 'Lo revisamos' where tipo = 'solicitud';
select pg_temp.igual((select veces from public.preguntas_por_atender limit 1), 2, 'veces de la pregunta más repetida (sin importar mayúsculas ni espacios)');
select pg_temp.igual((select veces from public.preguntas_por_modo where le_toca = 'periodista' and se_pregunto_en = 'ciudadano'), 1, 'preguntas que le tocaban al modo Periodista y se hicieron en Ciudadano');
reset role;

set role anon;
reset request.jwt.claim.sub;
select pg_temp.igual((select count(*) from public.foro_hilos), 1, 'hilos aprobados que ve el público');
reset role;

-- 5. El límite por minuto.
set role service_role;
select pg_temp.igual((select count(*) from generate_series(1, 5) g where public.limite_ok('huella', 'ia', 3, 60)), 3, 'consultas que deja pasar un límite de 3 por minuto');
reset role;

-- 6. La bóveda de evidencias: pública para leer, inalterable para todos.
set role service_role;
insert into public.evidencias (url, sha256, bytes, tipo, copiado, ruta, usos) values
  ('https://www.dof.gob.mx/ejemplo.pdf', repeat('a', 64), 1024, 'application/pdf', '2026-10-26', repeat('a', 64) || '.pdf', '{cotejo:ejemplo:0}'),
  ('https://www.dof.gob.mx/ejemplo.pdf', repeat('b', 64), 2048, 'application/pdf', '2026-10-27', null, '{cotejo:ejemplo:0}');
insert into storage.objects (bucket_id, name) values ('boveda', repeat('a', 64) || '.pdf');
select pg_temp.debe_fallar($$insert into public.evidencias (url, sha256, bytes, copiado) values ('https://x.mx/a', 'no-es-huella', 1, '2026-10-27')$$, 'una huella que no es SHA-256');
select pg_temp.debe_fallar($$insert into public.evidencias (url, sha256, bytes, copiado) values ('javascript:alert(1)', repeat('c', 64), 1, '2026-10-27')$$, 'una dirección que no es http');
select pg_temp.debe_fallar($$insert into public.evidencias (url, sha256, bytes, copiado) values ('https://www.dof.gob.mx/ejemplo.pdf', repeat('a', 64), 1024, '2026-10-28')$$, 'la misma huella dos veces');
select pg_temp.debe_fallar($$update public.evidencias set sha256 = repeat('d', 64)$$, 'corregir una huella, ni con la llave de servicio');
select pg_temp.debe_fallar($$delete from public.evidencias$$, 'borrar una evidencia, ni con la llave de servicio');
reset role;

set role anon;
select pg_temp.igual((select count(*) from public.evidencias), 2, 'evidencias que ve el público');
select pg_temp.igual((select cambios from public.evidencias_vigentes where url = 'https://www.dof.gob.mx/ejemplo.pdf'), 1, 'veces que cambió el documento de ejemplo');
select pg_temp.igual((select count(*) from storage.objects where bucket_id = 'boveda'), 1, 'archivos de la bóveda que ve el público');
select pg_temp.debe_fallar($$insert into public.evidencias (url, sha256, bytes, copiado) values ('https://falsa.mx/x', repeat('e', 64), 1, '2026-10-27')$$, 'que el público plante una evidencia');
select pg_temp.debe_fallar($$insert into storage.objects (bucket_id, name) values ('boveda', 'falso.pdf')$$, 'que el público suba un archivo a la bóveda');
reset role;

set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.debe_fallar($$insert into public.evidencias (url, sha256, bytes, copiado) values ('https://falsa.mx/y', repeat('f', 64), 1, '2026-10-27')$$, 'que la administración escriba evidencias sin la llave de servicio');
delete from storage.objects where bucket_id = 'boveda';
select pg_temp.igual((select count(*) from storage.objects where bucket_id = 'boveda'), 1, 'archivos de la bóveda tras un intento de borrarlos sin la llave de servicio');
reset role;
reset request.jwt.claim.sub;

-- 7. Los códigos de acceso (29-10-2026): solo la administración los genera y
-- los ve; el público canjea por la función (llave de servicio).
set role anon;
select pg_temp.debe_fallar($$select count(*) from public.codigos$$, 'que el público lea los códigos');
select pg_temp.debe_fallar($$select public.canjear_codigo('ABCD2345')$$, 'que el público canjee sin pasar por la función');
select pg_temp.debe_fallar($$select public.generar_codigos(1, interval '1 day')$$, 'que el público genere códigos');
reset role;

set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.debe_fallar($$select public.generar_codigos(1, interval '1 day')$$, 'que una cuenta común genere códigos');
select pg_temp.debe_fallar($$select * from public.codigos_lista()$$, 'que una cuenta común vea la lista de códigos');
select pg_temp.debe_fallar($$insert into public.codigos (codigo, duracion) values ('ABCD2345', interval '1 day')$$, 'que una cuenta común escriba un código');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select count(*) as n from public.generar_codigos(3, interval '7 days', 1, null, 'Prueba semana') \gset
select pg_temp.igual(:n, 3, 'códigos de una semana generados');
select count(*) as n from public.generar_codigos(1, interval '1 day', 2, null, 'Grupo') \gset
select pg_temp.igual((select count(*) from public.generar_codigos(1, interval '100 years', 1, null, 'Ilimitado')), 1, 'un código ilimitado');
select count(*) as n from public.generar_codigos(1, interval '1 day', 1, now() - interval '1 hour', 'Ya vencido') \gset
select pg_temp.debe_fallar($$select public.generar_codigos(501, interval '1 day')$$, 'generar más de 500 códigos de una vez');
select pg_temp.debe_fallar($$select public.generar_codigos(1, interval '10 years')$$, 'un código de más de cinco años');
select pg_temp.igual((select count(*) from public.codigos where codigo ~ '^[23456789ABCDEFGHJKMNPQRSTUVWXYZ]{8}$' and codigo ~ '[0-9]' and codigo ~ '[A-Z]'), 6,
  'los generados al azar llevan letras y números revueltos, sin 0, 1, O, I ni L');
select codigo as c1 from public.codigos where nota = 'Prueba semana' order by id limit 1 \gset
select codigo as c2 from public.codigos where nota = 'Prueba semana' order by id offset 1 limit 1 \gset
select codigo as cg from public.codigos where nota = 'Grupo' \gset
select codigo as cv from public.codigos where nota = 'Ya vencido' \gset
reset role;
reset request.jwt.claim.sub;

set role service_role;
select (public.canjear_codigo(:'c1'))->>'pase' as pase \gset
select pg_temp.igual((select count(*) from public.pases where id = :'pase'), 1, 'pase creado al canjear');
select pg_temp.igual(abs(extract(epoch from public.pase_hasta(:'pase') - (now() + interval '7 days')))::bigint / 60, 0, 'minutos de diferencia con una semana desde el canje');
select pg_temp.igual(((public.canjear_codigo(:'c1')) ->> 'motivo' = 'agotado')::int, 1, 'un código de un uso, canjeado otra vez');
select pg_temp.igual(((public.canjear_codigo(:'c1', :'pase')) ->> 'motivo' = 'ya_canjeado')::int, 1, 'el mismo pase con el mismo código');
select pg_temp.igual(((public.canjear_codigo(:'cg', :'pase')) ->> 'ok')::boolean::int, 1, 'un segundo código en el mismo pase');
select pg_temp.igual(abs(extract(epoch from public.pase_hasta(:'pase') - (now() + interval '8 days')))::bigint / 60, 0, 'minutos de diferencia con ocho días (el tiempo se suma)');
select pg_temp.igual(((public.canjear_codigo(lower(substr(:'c2', 1, 4)) || ' - ' || lower(substr(:'c2', 5)))) ->> 'ok')::boolean::int, 1, 'un código escrito en minúsculas y con guion');
select pg_temp.igual(((public.canjear_codigo(:'cv')) ->> 'motivo' = 'vencido')::int, 1, 'un código que ya no se podía canjear');
select pg_temp.igual(((public.canjear_codigo('ABC')) ->> 'motivo' = 'formato')::int, 1, 'un código mal escrito');
select pg_temp.igual(((public.canjear_codigo('ZZZZ2222')) ->> 'motivo' = 'no_valido')::int, 1, 'un código que no existe');
select pg_temp.igual(((public.canjear_codigo('OOOO1111')) ->> 'motivo' = 'no_valido')::int, 1, 'un código con O y 1 que nadie creó: no existe');
reset role;

set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select public.revocar_codigo((select id from public.codigos where codigo = :'cg'));
select pg_temp.igual((select count(*) from public.codigos_lista() where estado = 'revocado'), 1, 'códigos revocados en la lista');
select pg_temp.igual((select count(*) from public.codigos_lista() where estado = 'en_uso'), 2, 'códigos en uso en la lista');
select pg_temp.igual((select count(*) from public.codigos_lista() where estado = 'sin_usar'), 2, 'códigos sin usar en la lista');
select pg_temp.igual((select count(*) from public.codigos_lista() where estado = 'vencido'), 1, 'códigos vencidos en la lista');
reset role;
reset request.jwt.claim.sub;
set role service_role;
select pg_temp.igual(abs(extract(epoch from public.pase_hasta(:'pase') - (now() + interval '7 days')))::bigint / 60, 0, 'minutos de diferencia con una semana tras revocar el segundo código');
select pg_temp.igual(((public.canjear_codigo(:'cg')) ->> 'motivo' = 'no_valido')::int, 1, 'un código revocado');
reset role;

-- 7 bis. Los códigos propios (30-10-2026): los escribe la administración.
set role anon;
select pg_temp.debe_fallar($$select public.crear_codigo('23456789', interval '1 day')$$, 'que el público cree un código propio');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.debe_fallar($$select public.crear_codigo('23456789', interval '1 day')$$, 'que una cuenta común cree un código propio');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.igual((select count(*) from public.crear_codigo('2345-6789', interval '3 days', 5, null, 'Taller')), 1, 'un código propio, escrito con guion');
select pg_temp.igual((select count(*) from public.codigos where codigo = '23456789' and usos_max = 5), 1, 'el código propio se guarda sin guion');
select pg_temp.debe_fallar($$select public.crear_codigo('2345 6789', interval '1 day')$$, 'un código propio repetido');
select pg_temp.igual((select count(*) from public.crear_codigo('pase-tall', interval '1 day')), 1, 'un código propio de puras letras, en minúsculas y con guion');
select pg_temp.igual((select count(*) from public.codigos where codigo = 'PASETALL'), 1, 'se guarda en mayúsculas y sin guion');
select pg_temp.debe_fallar($$select public.crear_codigo('PAÑO2345', interval '1 day')$$, 'un código propio con Ñ');
select pg_temp.igual((select count(*) from public.crear_codigo('1000 0001', interval '1 day', 1, null, null)), 1, 'un código propio con ceros y unos, sin nota');
select pg_temp.debe_fallar($$select public.crear_codigo('234567', interval '1 day')$$, 'un código propio de menos de 8 números');
reset role;
reset request.jwt.claim.sub;
set role service_role;
select pg_temp.igual(((public.canjear_codigo('2345-6789')) ->> 'ok')::boolean::int, 1, 'el código propio se canjea');
select pg_temp.igual(((public.canjear_codigo('1000-0001')) ->> 'ok')::boolean::int, 1, 'un código con ceros y unos se canjea');
reset role;

-- 8. «Obtén uno»: las solicitudes de código (29-10-2026).
set role anon;
select pg_temp.debe_fallar($$select count(*) from public.solicitudes_codigo$$, 'que el público lea las solicitudes de código');
select pg_temp.debe_fallar($$select public.solicitar_codigo('x@y.mx', null, null, true)$$, 'que el público pida un código sin pasar por la función');
reset role;
set role service_role;
select pg_temp.igual(((public.solicitar_codigo('Ana@Ejemplo.mx', 'Ana', 'Soy contadora', true, 'h1')) ->> 'ok')::boolean::int, 1, 'una solicitud de código');
select pg_temp.igual(((public.solicitar_codigo('ana@ejemplo.mx', null, null, true)) ->> 'ok')::boolean::int, 1, 'la misma persona pide otra vez');
select pg_temp.igual(((public.solicitar_codigo('b@ejemplo.mx', null, null, false)) ->> 'motivo' = 'aviso')::int, 1, 'una solicitud sin aceptar el aviso');
select pg_temp.igual(((public.solicitar_codigo('no-es-correo', null, null, true)) ->> 'motivo' = 'correo')::int, 1, 'una solicitud sin correo válido');
select pg_temp.igual((select count(*) from public.solicitudes_codigo), 1, 'solicitudes guardadas (sin duplicar el mismo correo)');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.debe_fallar($$select * from public.solicitudes_lista()$$, 'que una cuenta común vea las solicitudes');
select pg_temp.debe_fallar($$select public.atender_solicitud(1, interval '1 day')$$, 'que una cuenta común atienda una solicitud');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select (public.atender_solicitud((select id from public.solicitudes_codigo limit 1), interval '3 days')) ->> 'codigo' as cs \gset
select pg_temp.igual((select count(*) from public.solicitudes_lista() where estado = 'enviada' and codigo = :'cs' and duracion = '3 days'), 1, 'solicitud atendida con su código de 3 días');
reset role;
reset request.jwt.claim.sub;
set role service_role;
select pg_temp.igual(((public.canjear_codigo(:'cs')) ->> 'ok')::boolean::int, 1, 'el código de la solicitud se canjea');
select pg_temp.igual(((public.solicitar_codigo('ana@ejemplo.mx', null, 'Se me acabó el tiempo', true)) ->> 'ok')::boolean::int, 1, 'pedir más tiempo después de usarlo');
select pg_temp.igual((select count(*) from public.solicitudes_codigo where correo = 'ana@ejemplo.mx'), 2, 'solicitudes del mismo correo tras usar su código');
reset role;

-- 9. Los envíos se guardan 12 meses (30-10-2026).
insert into public.envios (tipo, asunto, texto, correo, acepta_aviso, creado) values
  ('tema', 'Viejo', 'Un envío de hace más de un año', 'v@ejemplo.mx', true, now() - interval '13 months');
insert into public.envios (tipo, asunto, texto, estado, correo, acepta_aviso, creado) values
  ('errata', 'Errata vieja', 'Una fe de erratas publicada hace más de un año', 'publicado', 'e@ejemplo.mx', true, now() - interval '13 months');
insert into public.envios (tipo, asunto, texto) values ('tema', 'Nuevo', 'Un envío de hoy, que barre los viejos');
select pg_temp.igual((select count(*) from public.envios where asunto = 'Viejo'), 0, 'un envío de hace más de 12 meses se borra');
select pg_temp.igual((select count(*) from public.envios where asunto = 'Errata vieja' and correo is null), 1, 'una errata publicada vieja se queda sin correo');
select pg_temp.igual((select count(*) from public.envios where asunto = 'Nuevo'), 1, 'el envío nuevo se guarda');
-- Las preguntas sin respuesta también, 12 meses (20261119000002).
insert into public.preguntas_bot (pregunta, motivo, version, creado) values ('¿pregunta de hace más de un año?', 'sin', '20251001a', now() - interval '13 months');
insert into public.preguntas_bot (pregunta, motivo, version) values ('¿pregunta de hoy que barre las viejas?', 'sin', '20261119j');
select pg_temp.igual((select count(*) from public.preguntas_bot where pregunta like '%hace más de un año%'), 0, 'una pregunta de hace más de 12 meses se borra');
select pg_temp.igual((select count(*) from public.preguntas_bot where pregunta like '%de hoy que barre%'), 1, 'la pregunta nueva se guarda');

-- 10. El código semanal de la administración (30-10-2026).
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.debe_fallar($$select public.codigo_admin_semana()$$, 'que una cuenta común vea el código de la administración');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select (public.codigo_admin_semana()) ->> 'codigo' as ca \gset
select pg_temp.igual(((public.codigo_admin_semana()) ->> 'codigo' = :'ca')::int, 1, 'el código de la semana es el mismo al pedirlo otra vez');
select (public.codigo_admin_semana(true)) ->> 'codigo' as cb \gset
select pg_temp.igual((:'ca' <> :'cb')::int, 1, 'cambiarlo antes da un código nuevo');
reset role;
reset request.jwt.claim.sub;
select pg_temp.igual((select count(*) from public.codigos where codigo = :'ca' and revocado), 1, 'el código anterior queda revocado');
set role service_role;
select pg_temp.igual(((public.canjear_codigo(:'ca')) ->> 'ok' = 'true')::int, 0, 'el código anterior ya no abre');
select (public.canjear_codigo(:'cb')) ->> 'hasta' as hb \gset
select pg_temp.igual((:'hb'::timestamptz <= date_trunc('week', now() at time zone 'America/Mexico_City') at time zone 'America/Mexico_City' + interval '7 days')::int, 1,
  'el acceso de la administración termina el lunes');
reset role;

-- 11. Orden en la tabla de códigos: editar, archivar y eliminar (30-10-2026).
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.debe_fallar($$select public.editar_codigo(1, 'x', 1, null, null)$$, 'que una cuenta común edite un código');
select pg_temp.debe_fallar($$select public.archivar_codigo(1)$$, 'que una cuenta común archive un código');
select pg_temp.debe_fallar($$select public.eliminar_codigo(1)$$, 'que una cuenta común elimine un código');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select id as ie from public.generar_codigos(1, interval '1 day', 1, null, 'Para editar') \gset
select public.editar_codigo(:ie, '  Taller de prensa ', 3, now() + interval '2 days', interval '5 days');
select pg_temp.igual((select count(*) from public.codigos where id = :ie and nota = 'Taller de prensa' and usos_max = 3
  and duracion = interval '5 days' and canjear_antes > now()), 1, 'un código editado guarda su nota, usos, fecha y duración');
select public.editar_codigo(:ie, '', 3, null, interval '5 days');
select pg_temp.igual((select count(*) from public.codigos where id = :ie and nota is null and canjear_antes is null), 1, 'editar puede quitar la nota y la fecha límite');
select pg_temp.debe_fallar(format($$select public.editar_codigo(%s, null, 1, null, interval '10 years')$$, :ie), 'editar un código a más de cinco años');
select pg_temp.debe_fallar($$select public.editar_codigo((select id from public.codigos where semanal and not revocado), 'x', 1, null, null)$$, 'editar el código de la semana');
select pg_temp.debe_fallar($$select public.eliminar_codigo((select id from public.codigos where semanal and not revocado))$$, 'eliminar el código de la semana');
select public.archivar_codigo(:ie);
select pg_temp.igual((select count(*) from public.codigos_lista() where id = :ie and archivado), 1, 'un código archivado sigue en la lista, marcado');
select public.archivar_codigo(:ie, false);
select pg_temp.igual((select count(*) from public.codigos_lista() where id = :ie and not archivado), 1, 'un código se puede desarchivar');
select public.archivar_inactivos() as na \gset
select pg_temp.igual((select count(*) from public.codigos_lista() where archivado and estado not in ('revocado', 'terminado', 'vencido')), 0,
  'archivar los inactivos no toca los que siguen sirviendo');
select pg_temp.igual((:na > 0)::int, 1, 'archivar los inactivos archiva los revocados, terminados y vencidos');
select pg_temp.igual(((select count(*) from public.codigos_lista() where estado = 'en_uso' and not archivado) > 0)::int, 1, 'los códigos en uso se quedan a la vista');
select public.eliminar_codigo(:ie);
select pg_temp.igual((select count(*) from public.codigos where id = :ie), 0, 'un código eliminado se borra');
reset role;
reset request.jwt.claim.sub;

-- 12. El registro de uso de cada código (30-10-2026).
set role anon;
select pg_temp.debe_fallar($$select * from public.codigo_uso()$$, 'que el público vea el uso de los códigos');
select pg_temp.debe_fallar($$select public.pase_consulta(gen_random_uuid())$$, 'que el público anote días de uso sin la función');
select pg_temp.debe_fallar($$select count(*) from public.pase_dias$$, 'que el público lea los días de uso');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.debe_fallar($$select * from public.codigo_uso()$$, 'que una cuenta común vea el uso de los códigos');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select codigo as cu, id as iu from public.generar_codigos(1, interval '7 days', 2, null, 'Uso') \gset
reset role;
reset request.jwt.claim.sub;
set role service_role;
select (public.canjear_codigo(:'cu'))->>'pase' as pu \gset
select (public.canjear_codigo(:'cu'))->>'pase' as pu2 \gset
select pg_temp.igual((public.pase_consulta(:'pu') > now() + interval '6 days')::int, 1, 'la consulta diaria devuelve hasta cuándo abre');
select public.pase_consulta(:'pu');
select pg_temp.igual((select count(*) from public.pase_dias where pase_id = :'pu'), 1, 'el canje y las consultas del mismo día cuentan un solo día');
insert into public.pase_dias values (:'pu', current_date - 3);
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.igual((select count(*) from public.codigo_uso(:iu)), 2, 'un renglón por persona que canjeó el código');
select pg_temp.igual((select dias from public.codigo_uso(:iu) where persona = 1), 2, 'días de uso de la primera persona');
select pg_temp.igual((select count(*) from public.codigo_uso(:iu) where persona = 2 and dias = 1 and hasta > now() and nombre is null), 1,
  'la segunda persona: un día, su acceso vigente y sin nombre (no vino de una solicitud)');
select pg_temp.igual((select count(*) from public.codigo_uso() where correo = 'ana@ejemplo.mx'), 1, 'el código de una solicitud trae el correo de quien lo pidió');
reset role;
reset request.jwt.claim.sub;

-- 13. El código maestro de la administración (30-10-2026).
set role anon;
select pg_temp.debe_fallar($$select public.fijar_codigo_admin('40417263')$$, 'que el público ponga el código maestro');
select pg_temp.debe_fallar($$select public.revisar_codigo_admin('40417263')$$, 'que el público pruebe el código maestro sin la función');
select pg_temp.debe_fallar($$select count(*) from public.admin_codigo$$, 'que el público lea la huella del código maestro');
select pg_temp.debe_fallar($$select count(*) from public.admin_entradas$$, 'que el público lea las entradas de la administración');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.debe_fallar($$select public.fijar_codigo_admin('40417263')$$, 'que una cuenta común ponga el código maestro');
select pg_temp.debe_fallar($$select public.codigo_admin_info()$$, 'que una cuenta común vea el código maestro');
select pg_temp.debe_fallar($$select count(*) from public.admin_codigo$$, 'que una cuenta común lea la huella');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.igual((public.codigo_admin_info()->>'puesto')::boolean::int, 0, 'sin código maestro al principio');
select pg_temp.debe_fallar($$select public.fijar_codigo_admin('1234567')$$, 'un código maestro de 7 números');
select pg_temp.debe_fallar($$select public.fijar_codigo_admin('11111111')$$, 'un código maestro demasiado fácil');
select codigo as cm from public.crear_codigo('55501234', interval '1 day') \gset
select public.fijar_codigo_admin('4041-7263');
select pg_temp.igual((public.codigo_admin_info()->>'puesto')::boolean::int, 1, 'el código maestro quedó puesto');
reset role;
reset request.jwt.claim.sub;
select pg_temp.igual((select (huella like '$2%')::int from public.admin_codigo), 1, 'se guarda solo su huella bcrypt, nunca en claro');
set role service_role;
select pg_temp.igual((public.revisar_codigo_admin('40417264') is null)::int, 1, 'un código maestro equivocado no abre');
select pg_temp.igual((public.revisar_codigo_admin('40417263') = '00000000-0000-0000-0000-0000000000ad')::int, 1, 'el código maestro reconoce a la administración');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.igual(jsonb_array_length(public.codigo_admin_info()->'entradas'), 1, 'la entrada con el código maestro quedó anotada (y la fallida no)');
select public.fijar_codigo_admin('40417299');
reset role;
reset request.jwt.claim.sub;
set role service_role;
select pg_temp.igual((public.revisar_codigo_admin('40417263') is null)::int, 1, 'al cambiarlo, el código anterior deja de abrir');
reset role;

-- 14. Letras y números (30-10-2026).
set role service_role;
select pg_temp.igual(((public.canjear_codigo('pase-tall')) ->> 'ok')::boolean::int, 1, 'un código de puras letras se canjea, en minúsculas');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.igual((select count(*) from public.generar_codigos(200, interval '1 day', 1, null, 'Revueltos') where codigo ~ '[0-9]' and codigo ~ '[A-Z]'), 200,
  '200 generados al azar: todos con letras y números');
select pg_temp.igual((select count(*) from public.crear_codigo('AB12CD34', interval '1 day')), 1, 'un código propio revuelto');
select public.fijar_codigo_admin('ma3str0x');
reset role;
reset request.jwt.claim.sub;
set role service_role;
select pg_temp.igual((public.revisar_codigo_admin('MA3STR0X') = '00000000-0000-0000-0000-0000000000ad')::int, 1, 'un código maestro con letras, sin importar mayúsculas');
reset role;
-- 15. El maestro puede ser un código común que ya existía (30-10-2026).
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select public.fijar_codigo_admin('5550-1234');
select pg_temp.igual((select count(*) from public.codigos where codigo = '55501234' and archivado and not revocado and nota like '%código maestro%'), 1,
  'el código común con ese número se archiva (sin revocarlo) y lo dice su nota');
reset role;
reset request.jwt.claim.sub;
set role service_role;
select pg_temp.igual((public.revisar_codigo_admin('55501234') = '00000000-0000-0000-0000-0000000000ad')::int, 1, 'y ese número ya abre como código maestro');
reset role;

-- 16. La operación para cobrar (07-11-2026): todo cerrado al público.
set role anon;
select pg_temp.igual((select count(*) from public.planes), 0, 'el público no ve planes mientras ninguno está publicado');
select pg_temp.debe_fallar($$select * from public.clientes$$, 'el público lee los clientes');
select pg_temp.debe_fallar($$select * from public.vigia_cartera$$, 'el público lee la cartera del Vigía');
select pg_temp.debe_fallar($$select * from public.pagos$$, 'el público lee los pagos');
select pg_temp.debe_fallar($$select public.anotar_aviso('AAA010101AAA', 'alta_69b', 'x')$$, 'el público anota un aviso');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.igual((select count(*) from public.clientes), 0, 'una persona con cuenta no ve clientes');
select pg_temp.debe_fallar($$insert into public.clientes (tipo, nombre, correo, acepta_aviso) values ('moral', 'Mía SA', 'm@x.mx', true)$$, 'una persona con cuenta crea un cliente');
update public.planes set publicado = true, precio_mxn = 1 where id = 'profesional';
reset role;
select pg_temp.igual((select count(*) from public.planes where publicado), 0, 'una persona con cuenta no puede publicar un precio');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set role authenticated;
select pg_temp.debe_fallar($$update public.planes set publicado = true where id = 'profesional'$$, 'publicar un plan de pago sin precio');
insert into public.clientes (tipo, nombre, correo, rfc, acepta_aviso) values ('moral', 'Ejemplo SA de CV', 'pagos@ejemplo.mx', 'EJE010101AB1', true);
select pg_temp.debe_fallar($$insert into public.clientes (tipo, nombre, correo, acepta_aviso) values ('moral', 'Sin aviso', 's@x.mx', false)$$, 'un cliente sin aceptar el aviso de privacidad');
insert into public.contrataciones (cliente_id, plan_id) select id, 'profesional' from public.clientes where rfc = 'EJE010101AB1';
insert into public.vigia_cartera (cliente_id, rfc) select id, 'PRO020202XY9' from public.clientes where rfc = 'EJE010101AB1';
select pg_temp.debe_fallar($$insert into public.vigia_cartera (cliente_id, rfc) select id, 'PEPJ800101AB1' from public.clientes limit 1$$, 'guardar el RFC de una persona física en la cartera');
select pg_temp.debe_fallar($$insert into public.pagos (via, monto_mxn) values ('publicidad', 100)$$, 'un pago por publicidad');
insert into public.pagos (via, monto_mxn, fecha) values ('servicio', 1500, '2026-11-07');
reset role;
reset request.jwt.claim.sub;
set role service_role;
select pg_temp.igual(public.anotar_aviso('pro020202xy9', 'alta_69b', 'Entró como presunto a la lista 69-B.', 'https://www.gob.mx/sat'), 1, 'el Vigía anota un aviso al cliente que sigue ese RFC');
select pg_temp.igual(public.anotar_aviso('OTR030303ZZ0', 'alta_69b', 'Nada.'), 0, 'y ninguno a quien no lo sigue');
reset role;
set role anon;
select pg_temp.igual((select pagos from public.ingresos_por_via(2026) where via = 'servicio'), 1, 'la cuenta pública por vía se puede leer sin datos del cliente');
reset role;

-- 13. El control interno (18-11-2026): renovar, la bitácora y la medición de uso.
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select count(*) as n from public.crear_codigo('RENO2345', interval '1 day', 1, null, 'Para renovar') \gset
select id as ir from public.codigos where codigo = 'RENO2345' \gset
reset role;
reset request.jwt.claim.sub;
set role service_role;
select (public.canjear_codigo('RENO2345'))->>'pase' as pr \gset
update public.canjes set en = now() - interval '3 days' where pase_id = :'pr';
select pg_temp.igual((public.pase_hasta(:'pr') < now())::int, 1, 'el pase de un día canjeado hace tres ya se acabó');
select pg_temp.igual(public.registrar_uso(:'pr', 'sesion0001', '[{"tipo":"vista","pagina":"planisferio.html"},{"tipo":"tiempo","pagina":"planisferio.html","segundos":"600"},{"tipo":"clic","pagina":"planisferio.html","destino":"planisferio-jal.html","etiqueta":"Jalisco"},{"tipo":"pregunta","pagina":"herramienta-inspector-pregunta.html","modo":"periodista","destino":"noticias-auditavision.html"},{"tipo":"espia","pagina":"index.html"},{"tipo":"vista","pagina":"https://otro.sitio/x"}]'::jsonb), 4,
  'el registro de uso guarda los cuatro eventos con forma y tira los otros dos');
select pg_temp.igual((select count(*) from public.uso_eventos where seccion = 'Planisferio'), 3, 'la sección sale de la página');
select pg_temp.igual(public.registrar_uso(null, 'mala sesion!', '[{"tipo":"vista","pagina":"index.html"}]'::jsonb), 0, 'una sesión mal formada no se guarda');
reset role;
set role anon;
select pg_temp.debe_fallar($$select public.registrar_uso(null, 'sesion0002', '[{"tipo":"vista","pagina":"index.html"}]'::jsonb)$$, 'que el público escriba directo en el uso');
select pg_temp.debe_fallar($$select count(*) from public.uso_eventos$$, 'que el público lea el uso');
select pg_temp.debe_fallar($$select public.uso_tablero(30)$$, 'que el público vea el tablero');
select pg_temp.debe_fallar($$select count(*) from public.bitacora_admin$$, 'que el público lea la bitácora');
select pg_temp.debe_fallar($$select public.renovar_codigo(1, interval '1 day')$$, 'que el público renueve un código');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.debe_fallar($$select public.uso_tablero(30)$$, 'que una cuenta común vea el tablero');
select pg_temp.debe_fallar($$select * from public.bitacora_lista()$$, 'que una cuenta común lea la bitácora');
select pg_temp.debe_fallar($$select public.renovar_codigo(1, interval '1 day')$$, 'que una cuenta común renueve un código');
select pg_temp.debe_fallar($$insert into public.bitacora_admin (quien, accion) values ('yo', 'borré')$$, 'que una cuenta común escriba en la bitácora');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select public.revocar_codigo(:ir);
select pg_temp.igual(public.renovar_codigo(:ir, interval '7 days', 2, null), 1, 'renovar le da más tiempo a la persona que lo canjeó');
select pg_temp.igual((select count(*) from public.codigos where id = :ir and not revocado and usos_max = 3), 1, 'renovar quita la revocación y suma personas');
select pg_temp.debe_fallar($$select public.renovar_codigo((select id from public.codigos where codigo = 'RENO2345'), interval '-1 day')$$, 'renovar con tiempo negativo');
select pg_temp.debe_fallar($$select public.renovar_codigo((select id from public.codigos where codigo = 'RENO2345'), null, 0, now() - interval '1 day')$$, 'renovar con una fecha para canjear que ya pasó');
select pg_temp.igual((select minutos from public.codigo_uso(:ir) where persona = 1), 10, 'minutos de uso de la persona');
select pg_temp.igual((select vistas from public.codigo_uso(:ir) where persona = 1), 1, 'páginas vistas de la persona');
select pg_temp.igual((select renovado::int from public.codigo_uso(:ir) where persona = 1), 1, 'el registro dice que se le renovó');
select pg_temp.igual(((public.uso_tablero(30)) -> 'resumen' ->> 'minutos')::bigint, 10, 'el tablero suma los minutos');
select pg_temp.igual(((public.uso_tablero(30)) -> 'resumen' ->> 'preguntas')::bigint, 1, 'el tablero cuenta las preguntas al chat');
select pg_temp.igual(jsonb_array_length((public.uso_tablero(7)) -> 'por_dia'), 7, 'el tablero trae un renglón por día del periodo');
select pg_temp.igual((select count(*) from public.bitacora_lista() where objeto = 'RENO2345' and accion in ('creó', 'revocó', 'renovó') and quien = 'admin@ejemplo.mx'), 3,
  'la bitácora anota crear, revocar y renovar con el correo de la administración');
select pg_temp.igual((select count(*) from public.bitacora_lista() where objeto = 'RENO2345' and accion = 'editó'), 0, 'renovar no se anota también como edición');
select public.editar_codigo(:ir, 'Renovado', 3, null, interval '1 day');
select pg_temp.igual((select count(*) from public.bitacora_lista() where objeto = 'RENO2345' and accion = 'editó' and detalle ? 'nota'), 1, 'editar anota qué cambió');
reset role;
reset request.jwt.claim.sub;
set role service_role;
select pg_temp.igual((public.pase_hasta(:'pr') > now() + interval '6 days')::int, 1, 'el pase vencido abre siete días desde la renovación');
reset role;

-- Ronda 27A: códigos con tokens y temporalidad.
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select pg_temp.igual((select tokens from public.crear_codigo('TOKN2345', interval '30 days', 1, null, 'Tokens', 100)), 100, 'un código propio con 100 tokens');
select pg_temp.igual((select tokens_ilimitado::int from public.crear_codigo('ILIM2345', interval '7 days', 1, null, 'Ilimitados', null, true)), 1, 'un código con tokens ilimitados');
select pg_temp.igual((select count(*) from public.generar_codigos(2, interval '30 days', 1, null, 'Tokens al azar', 250) where tokens = 250), 2, 'códigos al azar con 250 tokens');
select pg_temp.debe_fallar($$select public.crear_codigo('AMBO2345', interval '7 days', 1, null, null, 35, true)$$, 'un código con tokens y también ilimitado');
select pg_temp.debe_fallar($$select public.crear_codigo('CERO2345', interval '7 days', 1, null, null, 0)$$, 'un código con cero tokens');
select pg_temp.igual((select tokens from public.codigos_lista() where codigo = 'TOKN2345'), 100, 'la lista dice los tokens del código');
select public.editar_codigo((select id from public.codigos where codigo = 'TOKN2345'), 'Tokens', 1, null, interval '30 days', 500);
select pg_temp.igual((select tokens from public.codigos where codigo = 'TOKN2345'), 500, 'editar cambia los tokens');
select public.editar_codigo((select id from public.codigos where codigo = 'TOKN2345'), 'Tokens', 1, null, interval '30 days');
select pg_temp.igual((select tokens from public.codigos where codigo = 'TOKN2345'), 500, 'editar sin tokens los deja como estaban');
select pg_temp.igual((select count(*) from public.bitacora_lista() where objeto = 'TOKN2345' and accion = 'editó' and detalle ? 'tokens'), 1, 'la bitácora anota el cambio de tokens');
select pg_temp.debe_fallar($$select public.editar_codigo((select id from public.codigos where codigo = 'TOKN2345'), 'x', 1, null, interval '30 days', -1, true)$$,
  'editar a ilimitado un código que da tokens');
reset role;
reset request.jwt.claim.sub;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.debe_fallar($$select public.crear_codigo('COMU2345', interval '1 day', 1, null, null, 35)$$, 'que una cuenta común cree un código con tokens');
reset role;
reset request.jwt.claim.sub;
set role service_role;
select public.canjear_codigo('TOKN2345') as ct \gset
select pg_temp.igual(((:'ct')::jsonb ->> 'tokens')::int, 500, 'el canje dice cuántos tokens da el código');
select pg_temp.igual((((:'ct')::jsonb ->> 'codigo_id') is not null)::int, 1, 'el canje dice qué código fue (para no sumarlo dos veces)');
select pg_temp.igual((((public.canjear_codigo('TOKN2345', ((:'ct')::jsonb ->> 'pase')::uuid)) ->> 'tokens') is null)::int, 1, 'el mismo pase no recibe dos veces los tokens');
select pg_temp.igual(((public.canjear_codigo('ILIM2345')) ->> 'ilimitado')::boolean::int, 1, 'el canje dice que el código es de tokens ilimitados');
reset role;

-- Ronda 28B: la solicitud se atiende con tokens.
set role service_role;
select public.solicitar_codigo('tokens@ejemplo.mx', 'Tokens', 'Quiero probar', true);
select public.solicitar_codigo('ilim@ejemplo.mx', null, null, true);
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.debe_fallar($$select public.atender_solicitud(1, interval '1 day', 100)$$, 'que una cuenta común atienda una solicitud con tokens');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
select public.atender_solicitud((select id from public.solicitudes_codigo where correo = 'tokens@ejemplo.mx'), interval '30 days', 250) as st \gset
select pg_temp.igual(((:'st')::jsonb ->> 'tokens')::int, 250, 'atender una solicitud dice los tokens de su código');
select pg_temp.igual((select tokens from public.codigos where codigo = (:'st')::jsonb ->> 'codigo'), 250, 'el código de la solicitud da 250 tokens');
select pg_temp.igual((select count(*) from public.bitacora_lista() where objeto = (:'st')::jsonb ->> 'codigo' and detalle ->> 'tokens' = '250'), 1, 'la bitácora anota los tokens del código de una solicitud');
select pg_temp.debe_fallar($$select public.atender_solicitud((select id from public.solicitudes_codigo where correo = 'ilim@ejemplo.mx'), interval '7 days', 35, true)$$,
  'atender una solicitud con tokens y también ilimitados');
select pg_temp.igual(((public.atender_solicitud((select id from public.solicitudes_codigo where correo = 'ilim@ejemplo.mx'), interval '7 days', null, true)) ->> 'ilimitado')::boolean::int, 1,
  'atender una solicitud con tokens ilimitados');
reset role;
reset request.jwt.claim.sub;

-- 20. El buzón de aprendizaje (20261128000001_aprendizaje.sql, Ronda 41).
set role service_role;
select pg_temp.igual(public.anotar_aprendizaje('¿Me conviene el RESICO si cobro [MONTO] al mes?', 'ciudadano', false, '20261128d')::int, 1, 'una duda nueva se guarda en el buzón');
select pg_temp.igual(public.anotar_aprendizaje('¿me conviene el resico si  cobro [MONTO] al mes?', 'ciudadano', true, '20261128d')::int, 0, 'la misma duda no se duplica');
select pg_temp.igual((select veces from public.preguntas_aprendizaje where pregunta_anonima like '%RESICO%'), 2, 'la duda repetida suma una vez');
select pg_temp.igual((select sin_respuesta::int from public.preguntas_aprendizaje where pregunta_anonima like '%RESICO%'), 1, 'y recuerda que alguna vez quedó sin respuesta');
select pg_temp.debe_fallar($$select public.anotar_aprendizaje('escríbeme a ana@ejemplo.mx')$$, 'una duda con un correo');
select pg_temp.debe_fallar($$select public.anotar_aprendizaje('gané $360,000 en el año')$$, 'una duda con un monto');
select pg_temp.debe_fallar($$select public.anotar_aprendizaje('mi RFC es XAXX010101000')$$, 'una duda con un RFC');
select pg_temp.debe_fallar($$select public.anotar_aprendizaje('mi teléfono es 5512345678')$$, 'una duda con un teléfono');
select pg_temp.debe_fallar($$select public.anotar_aprendizaje('¿y esto?', 'chismoso')$$, 'una duda con un modo que no existe');
select pg_temp.debe_fallar($$select public.anotar_aprendizaje(repeat('a', 401))$$, 'una duda de más de 400 caracteres');
insert into public.preguntas_aprendizaje (pregunta_anonima, estado, actualizada_en) values ('duda descartada hace más de un año', 'descartada', now() - interval '13 months');
select public.anotar_aprendizaje('¿Cómo deduzco mis lentes?', 'ciudadano');
select pg_temp.igual((select count(*) from public.preguntas_aprendizaje where pregunta_anonima like '%hace más de un año%'), 0, 'una duda descartada hace más de 12 meses se borra');
reset role;
set role anon;
select pg_temp.debe_fallar($$select count(*) from public.preguntas_aprendizaje$$, 'que el público lea el buzón de aprendizaje');
select pg_temp.debe_fallar($$insert into public.preguntas_aprendizaje (pregunta_anonima) values ('una duda directa')$$, 'que el público escriba directo en el buzón');
select pg_temp.debe_fallar($$update public.preguntas_aprendizaje set estado = 'integrada'$$, 'que el público cambie el buzón');
select pg_temp.debe_fallar($$delete from public.preguntas_aprendizaje$$, 'que el público borre el buzón');
select pg_temp.debe_fallar($$select public.anotar_aprendizaje('una duda sin pasar por la función')$$, 'que el público llame a anotar_aprendizaje');
select pg_temp.debe_fallar($$select * from public.aprendizaje_lista()$$, 'que el público liste el buzón');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.igual((select count(*) from public.preguntas_aprendizaje), 0, 'dudas del buzón que ve una cuenta común');
select pg_temp.debe_fallar($$select * from public.aprendizaje_lista()$$, 'que una cuenta común liste el buzón');
select pg_temp.debe_fallar($$select public.aprendizaje_marca(1, 'integrada', null)$$, 'que una cuenta común cambie el buzón');
select pg_temp.debe_fallar($$delete from public.preguntas_aprendizaje$$, 'que una cuenta común borre el buzón');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set request.jwt.claims = '{"aal":"aal1"}';
select pg_temp.debe_fallar($$select * from public.aprendizaje_lista()$$, 'que la administración con un solo factor liste el buzón');
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.igual((select count(*) from public.aprendizaje_lista()), 2, 'dudas del buzón que ve la administración');
select pg_temp.igual((select veces from public.aprendizaje_lista() limit 1), 2, 'la más repetida va primero');
select id as ap from public.aprendizaje_lista() limit 1 \gset
select pg_temp.igual((select count(*) from public.aprendizaje_marca(:ap, 'en_revision', '  Falta el dato del art. 113-E  ') where estado = 'en_revision' and nota_admin = 'Falta el dato del art. 113-E'), 1, 'la administración pasa una duda a revisión con su nota');
select pg_temp.debe_fallar(format($$select public.aprendizaje_marca(%s, 'resuelta', null)$$, :ap), 'un estado que no existe');
select pg_temp.debe_fallar($$select public.aprendizaje_marca(-1, 'integrada', null)$$, 'marcar una duda que no existe');
select pg_temp.debe_fallar($$delete from public.preguntas_aprendizaje$$, 'que la administración borre el buzón a mano');
select pg_temp.debe_fallar($$update public.preguntas_aprendizaje set pregunta_anonima = 'otra cosa'$$, 'que la administración reescriba una duda');
select pg_temp.igual((select count(*) from public.bitacora_lista() where accion = 'aprendizaje: en_revision' and detalle ->> 'antes' = 'nueva'), 1, 'la bitácora anota el cambio de estado de una duda');
reset role;
reset request.jwt.claim.sub;
set role service_role;
select pg_temp.igual(public.anotar_aprendizaje('¿Me conviene el RESICO si cobro [MONTO] al mes?')::int, 1, 'una duda que ya está en revisión entra otra vez como nueva');
reset role;

-- 21. La Mesa de Redacción Verificada del Noticiero (20261128000003_noticiero.sql, Ronda 50).
set role service_role;
select public.noticiero_anota('{"slug":"baja-el-ramo-33-a1","titulo":"¿Baja el Ramo 33?","resumen":"Circula un recorte.","que_circulo":"Según el medio, baja.","que_dicen_docs":"La base trae el Ramo 33.","que_falta":"El decreto.","medio_origen":"La Jornada","url_origen":"https://www.jornada.com.mx/n/1","tema":"finanzas","pregunta_auditor":"¿Para qué sirve el Ramo 33?","fuentes":[{"tit":"Ramo 33","ir":"numeros.html"}],"verificada":true,"cifras_ok":true,"evidencia_cifras":["33"],"origen_cifras":["12"],"extracto_origen":"Un extracto corto.","modelo":"modelo-de-prueba"}'::jsonb) as nt1 \gset
select pg_temp.igual((:nt1 is not null)::int, 1, 'el radar guarda un borrador');
select pg_temp.igual((select count(*) from public.noticiero_notas where id = :nt1 and estado = 'borrador' and origen = 'radar'), 1, 'toda nota nace en borrador');
select pg_temp.igual((public.noticiero_anota('{"slug":"otra-a2","titulo":"La misma liga","medio_origen":"La Jornada","url_origen":"https://www.jornada.com.mx/n/1"}'::jsonb) is null)::int, 1, 'la misma liga no entra dos veces');
select public.noticiero_anota('{"slug":"con-cifra-suelta-a3","estado":"publicada","titulo":"Una nota con una cifra suelta","medio_origen":"El Universal","url_origen":"https://www.eluniversal.com.mx/n/2","verificada":true,"cifras_ok":false,"cifras_sueltas":["resumen: 999"],"origen":"manual"}'::jsonb, 'admin@auditavision.test') as nt2 \gset
select pg_temp.igual((select count(*) from public.noticiero_notas where id = :nt2 and estado = 'borrador' and not verificada and origen = 'manual'), 1, 'la función no puede guardar una nota ya publicada, ni verificada sin candado');
select pg_temp.igual((select count(*) from public.bitacora_admin where accion = 'noticiero: verificó una nota' and quien = 'admin@auditavision.test'), 1, 'la nota pedida a mano queda en la bitácora con quién la pidió');
select pg_temp.debe_fallar($$select public.noticiero_anota('{"slug":"Con Mayúsculas","titulo":"Un slug mal hecho","medio_origen":"La Jornada"}'::jsonb)$$, 'un slug con mayúsculas y espacios');
select pg_temp.debe_fallar($$select public.noticiero_anota('{"slug":"liga-http-a4","titulo":"Una liga sin https","medio_origen":"La Jornada","url_origen":"http://ejemplo.mx/n"}'::jsonb)$$, 'una liga que no es https');
select pg_temp.debe_fallar($$select public.noticiero_anota('{"slug":"tema-raro-a5","titulo":"Un tema que no existe","medio_origen":"La Jornada","tema":"deportes"}'::jsonb)$$, 'un tema que no existe');
select pg_temp.debe_fallar(format($$update public.noticiero_notas set estado = 'publicada', publicada_en = now() where id = %s$$, :nt2), 'publicar a mano una nota que no pasó el candado de cifras');
insert into public.noticiero_notas (slug, estado, titulo, medio_origen, actualizada_en) values ('descartada-vieja-a6', 'descartada', 'Una nota descartada hace mucho', 'El Economista', now() - interval '7 months');
select public.noticiero_anota('{"slug":"no-es-del-tema-a7","estado":"descartada","titulo":"Una nota que no es de dinero público","medio_origen":"El Financiero","url_origen":"https://www.elfinanciero.com.mx/n/3"}'::jsonb) as nt3 \gset
select pg_temp.igual((select count(*) from public.noticiero_notas where slug = 'descartada-vieja-a6'), 0, 'una nota descartada hace más de 6 meses se borra');
reset role;
set role anon;
select pg_temp.igual((select count(*) from public.noticiero_notas), 0, 'borradores que ve el público');
select pg_temp.debe_fallar($$select * from public.noticiero_notas$$, 'que el público lea las columnas internas de una nota');
select pg_temp.debe_fallar($$select extracto_origen, evidencia_cifras, modelo from public.noticiero_notas$$, 'que el público lea el extracto, la evidencia o el modelo');
select pg_temp.debe_fallar($$insert into public.noticiero_notas (slug, titulo, medio_origen) values ('colada-a8', 'Una nota colada', 'Nadie')$$, 'que el público escriba una nota');
select pg_temp.debe_fallar($$update public.noticiero_notas set estado = 'publicada'$$, 'que el público publique una nota');
select pg_temp.debe_fallar($$delete from public.noticiero_notas$$, 'que el público borre una nota');
select pg_temp.debe_fallar($$select * from public.noticiero_lista()$$, 'que el público liste la mesa de redacción');
select pg_temp.debe_fallar($$select public.noticiero_estado(1, 'publicada')$$, 'que el público publique con noticiero_estado');
select pg_temp.debe_fallar($$select public.noticiero_anota('{"slug":"directa-a9","titulo":"Sin pasar por la función","medio_origen":"Nadie"}'::jsonb)$$, 'que el público llame a noticiero_anota');
select pg_temp.debe_fallar($$select public.noticiero_guarda(1, '{"titulo":"Otro título"}'::jsonb, true, '[]'::jsonb, 'nadie')$$, 'que el público llame a noticiero_guarda');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
select pg_temp.igual((select count(*) from public.noticiero_notas), 0, 'borradores que ve una cuenta común');
select pg_temp.debe_fallar($$select * from public.noticiero_lista()$$, 'que una cuenta común liste la mesa de redacción');
select pg_temp.debe_fallar(format($$select public.noticiero_estado(%s, 'publicada')$$, :nt1), 'que una cuenta común publique una nota');
select pg_temp.debe_fallar($$select public.noticiero_guarda(1, '{"titulo":"Otro título"}'::jsonb, true, '[]'::jsonb, 'nadie')$$, 'que una cuenta común edite sin pasar por el candado');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set request.jwt.claims = '{"aal":"aal1"}';
select pg_temp.debe_fallar($$select * from public.noticiero_lista()$$, 'que la administración con un solo factor liste la mesa de redacción');
select pg_temp.debe_fallar(format($$select public.noticiero_estado(%s, 'publicada')$$, :nt1), 'que la administración con un solo factor publique');
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.igual((select count(*) from public.noticiero_lista()), 3, 'notas que ve la administración');
select pg_temp.igual((select (estado = 'borrador')::int from public.noticiero_lista() limit 1), 1, 'los borradores van primero');
select pg_temp.debe_fallar(format($$select public.noticiero_estado(%s, 'publicada')$$, :nt2), 'que la administración publique una nota con cifras sin documento');
select pg_temp.debe_fallar(format($$select public.noticiero_estado(%s, 'lista')$$, :nt1), 'un estado que no existe');
select pg_temp.debe_fallar($$select public.noticiero_estado(-1, 'archivada')$$, 'cambiar una nota que no existe');
select pg_temp.debe_fallar($$select public.noticiero_guarda(1, '{"titulo":"Otro título"}'::jsonb, true, '[]'::jsonb, 'yo')$$, 'que la administración edite sin pasar por el candado de la función');
select pg_temp.debe_fallar($$delete from public.noticiero_notas$$, 'que la administración borre una nota a mano');
select pg_temp.debe_fallar($$update public.noticiero_notas set cifras_ok = true$$, 'que la administración se salte el candado a mano');
select pg_temp.igual((select count(*) from public.noticiero_estado(:nt1, 'publicada') where estado = 'publicada' and publicada_en is not null), 1, 'la administración publica una nota que pasó el candado');
select pg_temp.igual((select count(*) from public.bitacora_lista() where accion = 'noticiero: publicada' and detalle ->> 'antes' = 'borrador'), 1, 'la bitácora anota quién publicó');
reset role;
reset request.jwt.claim.sub;
reset request.jwt.claims;
set role anon;
select pg_temp.igual((select count(*) from public.noticiero_notas), 1, 'el público ve solo la nota publicada');
select pg_temp.igual((select count(*) from public.noticiero_notas where estado = 'publicada' and titulo = '¿Baja el Ramo 33?'), 1, 'y la lee con su título');
select pg_temp.igual((select count(*) from public.noticiero_notas where medio_origen = 'La Jornada' and url_origen = 'https://www.jornada.com.mx/n/1'), 1, 'con su medio y su liga de origen');
reset role;
set role service_role;
select pg_temp.igual((select count(*) from public.noticiero_guarda(:nt1, '{"resumen":"Son 999 millones."}'::jsonb, false, '["resumen: 999"]'::jsonb, 'admin@auditavision.test') where estado = 'borrador' and not cifras_ok and not verificada), 1, 'una nota publicada que se edita con una cifra suelta vuelve a borrador');
select pg_temp.igual((select count(*) from public.bitacora_admin where accion = 'noticiero: editó' and quien = 'admin@auditavision.test'), 1, 'la edición queda en la bitácora');
select pg_temp.igual((select count(*) from public.noticiero_guarda(:nt2, '{"titulo":"Una nota ya sin cifra suelta","que_falta":""}'::jsonb, true, '[]'::jsonb, 'admin@auditavision.test') where cifras_ok and que_falta is null and titulo like '%ya sin%'), 1, 'una nota corregida pasa el candado');
select pg_temp.debe_fallar($$select public.noticiero_guarda(-1, '{}'::jsonb, true, '[]'::jsonb, 'x')$$, 'editar una nota que no existe');
reset role;
set role anon;
select pg_temp.igual((select count(*) from public.noticiero_notas), 0, 'la nota que volvió a borrador ya no es pública');
reset role;

-- 22. El Ágora en vivo, con moderación previa (20261204000001_agora.sql, Ronda 63).
set role service_role;
select public.agora_anota_hilo('{"postura":"dato_doc","tema_id":"deuda","seudonimo":"@AuditoraMX_21","color":"#1a56b8","tesis":"El techo de deuda no es lo que se pedirá","contenido":"Un techo es un máximo autorizado.\nLa fuente lo dice así.","fuente_url":"https://dof.gob.mx/nota_detalle.php?codigo=5712345678901"}'::jsonb) as ag1 \gset
select public.agora_anota_hilo('{"postura":"pregunta","seudonimo":"@VozCívica","tesis":"¿Quién revisa el Ramo 33 de mi municipio?","contenido":"Busco el documento donde se publica."}'::jsonb) as ag2 \gset
select pg_temp.igual((select count(*) from public.agora_hilos where estado = 'pendiente'), 2, 'todo hilo nuevo entra pendiente');
select pg_temp.igual((select count(*) from public.agora_hilos where tema_id = 'general' and id = :ag2), 1, 'un hilo sin tema va al debate general');
select pg_temp.igual(jsonb_array_length(public.agora_muro()), 0, 'el muro no enseña nada pendiente');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Escríbeme a ana@ejemplo.mx para platicar."}'::jsonb)$$, 'un hilo con un correo');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Mi RFC es XAXX010101000 por si sirve."}'::jsonb)$$, 'un hilo con un RFC');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Mi CURP es GOMC900101HDFRRL09 por si sirve."}'::jsonb)$$, 'un hilo con una CURP');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Llámame al 5512345678 cuando quieras."}'::jsonb)$$, 'un hilo con un teléfono');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Llámame al 55 1234 5678 cuando quieras."}'::jsonb)$$, 'un hilo con un teléfono con espacios');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "Marca al 55-1234-5678 y pregunta", "contenido": "Busco el documento donde se publica."}'::jsonb)$$, 'un hilo con un teléfono en la tesis');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "Sin arroba", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Busco el documento donde se publica."}'::jsonb)$$, 'un seudónimo sin arroba');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@ana@ejemplo.mx", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Busco el documento donde se publica."}'::jsonb)$$, 'un seudónimo que es un correo');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Busco el documento donde se publica.", "fuente_url": "http://dof.gob.mx/nota"}'::jsonb)$$, 'una fuente que no es https');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Busco el documento donde se publica.", "fuente_url": "https://usuario@sitio.mx/x"}'::jsonb)$$, 'una fuente con arroba');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "a_favor", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Busco el documento donde se publica."}'::jsonb)$$, 'una postura que no existe');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Busco el documento donde se publica.", "tema_id": "chismes"}'::jsonb)$$, 'un tema que no existe');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "Busco el documento donde se publica.", "color": "red"}'::jsonb)$$, 'un color que no es hexadecimal');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{"postura": "pregunta", "seudonimo": "@VozCívica", "tesis": "¿Quién revisa el Ramo 33 de mi municipio?", "contenido": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}'::jsonb)$$, 'un argumento de más de 1,200 caracteres');
select pg_temp.debe_fallar(format($$select public.agora_anota_replica('{"hilo_id":%s,"seudonimo":"@Regio_10","contenido":"Coincido con el dato."}'::jsonb)$$, :ag1), 'replicar a un hilo que no está publicado');
select pg_temp.debe_fallar(format($$select public.agora_apoya(%s, repeat('a', 64))$$, :ag1), 'respaldar un hilo que no está publicado');
select pg_temp.debe_fallar(format($$select public.agora_reporta('hilo', %s, 'spam', null, repeat('a', 64))$$, :ag1), 'reportar un hilo que no está en el muro');
select pg_temp.igual((public.agora_estados(array[:ag1, :ag2]::bigint[], null) -> 'hilos' ->> (:ag1)::text = 'pendiente')::int, 1, 'quien envió sabe que su hilo sigue en revisión');
reset role;
set role anon;
select pg_temp.igual((select count(*) from public.agora_hilos), 0, 'hilos pendientes que ve el público');
select pg_temp.debe_fallar($$insert into public.agora_hilos (postura, seudonimo, tesis, contenido) values ('pregunta', '@Directo_10', 'Un hilo directo', 'Sin pasar por la función')$$, 'que el público escriba directo un hilo');
select pg_temp.debe_fallar($$insert into public.agora_hilos (estado, postura, seudonimo, tesis, contenido, publicado_en) values ('publicado', 'pregunta', '@Directo_10', 'Un hilo directo', 'Publicado sin revisión', now())$$, 'que el público se publique solo');
select pg_temp.debe_fallar($$update public.agora_hilos set estado = 'publicado', publicado_en = now()$$, 'que el público apruebe un hilo');
select pg_temp.debe_fallar($$delete from public.agora_hilos$$, 'que el público borre un hilo');
select pg_temp.debe_fallar($$select nota_admin from public.agora_hilos$$, 'que el público lea la nota de la administración');
select pg_temp.debe_fallar($$select count(*) from public.agora_apoyos$$, 'que el público lea los respaldos');
select pg_temp.debe_fallar($$select count(*) from public.agora_reportes$$, 'que el público lea los reportes');
select pg_temp.debe_fallar($$insert into public.agora_apoyos (hilo_id, huella) values (1, repeat('a', 64))$$, 'que el público escriba directo un respaldo');
select pg_temp.debe_fallar($$select public.agora_muro()$$, 'que el público llame a agora_muro sin pasar por la función');
select pg_temp.debe_fallar($$select public.agora_anota_hilo('{}'::jsonb)$$, 'que el público llame a agora_anota_hilo');
select pg_temp.debe_fallar($$select public.agora_apoya(1, repeat('a', 64))$$, 'que el público llame a agora_apoya');
select pg_temp.debe_fallar($$select public.agora_cola()$$, 'que el público vea la cola del Ágora');
select pg_temp.debe_fallar($$select public.agora_modera('hilo', 1, 'publicado')$$, 'que el público modere');
select pg_temp.debe_fallar($$select public.agora_fija(1, true)$$, 'que el público fije un debate');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.igual((select count(*) from public.agora_hilos), 0, 'hilos pendientes que ve una cuenta común');
select pg_temp.debe_fallar($$select public.agora_cola()$$, 'que una cuenta común vea la cola del Ágora');
select pg_temp.debe_fallar(format($$select public.agora_modera('hilo', %s, 'publicado')$$, :ag1), 'que una cuenta común apruebe un hilo');
select pg_temp.debe_fallar(format($$select public.agora_fija(%s, true)$$, :ag1), 'que una cuenta común fije un debate');
select pg_temp.debe_fallar($$update public.agora_hilos set estado = 'publicado', publicado_en = now()$$, 'que una cuenta común apruebe a mano');
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set request.jwt.claims = '{"aal":"aal1"}';
select pg_temp.debe_fallar($$select public.agora_cola()$$, 'que la administración con un solo factor vea la cola');
select pg_temp.debe_fallar(format($$select public.agora_modera('hilo', %s, 'publicado')$$, :ag1), 'que la administración con un solo factor apruebe');
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.igual(jsonb_array_length(public.agora_cola() -> 'hilos'), 2, 'hilos que ve la administración en la cola');
select pg_temp.debe_fallar(format($$select public.agora_fija(%s, true)$$, :ag1), 'fijar un debate que no está publicado');
select pg_temp.igual((public.agora_modera('hilo', :ag1, 'publicado') ->> 'estado' = 'publicado')::int, 1, 'la administración aprueba un hilo');
select pg_temp.igual((public.agora_modera('hilo', :ag2, 'rechazado', '  No trae argumento  ') ->> 'nota_admin' = 'No trae argumento')::int, 1, 'la administración rechaza un hilo con su nota');
select pg_temp.debe_fallar(format($$select public.agora_modera('hilo', %s, 'pendiente')$$, :ag1), 'regresar un hilo a pendiente');
select pg_temp.debe_fallar(format($$select public.agora_modera('hilo', %s, 'destacado')$$, :ag1), 'un estado que no existe');
select pg_temp.debe_fallar($$select public.agora_modera('hilo', -1, 'publicado')$$, 'moderar un hilo que no existe');
select pg_temp.debe_fallar($$select public.agora_modera('muro', 1, 'publicado')$$, 'moderar un tipo que no existe');
select pg_temp.debe_fallar(format($$select public.agora_fija(%s, true)$$, :ag2), 'fijar un debate rechazado');
select pg_temp.igual((public.agora_fija(:ag1, true) ->> 'fijado')::boolean::int, 1, 'la administración fija un debate publicado');
select pg_temp.debe_fallar($$delete from public.agora_hilos$$, 'que la administración borre un hilo a mano');
select pg_temp.debe_fallar($$update public.agora_hilos set contenido = 'otra cosa distinta'$$, 'que la administración reescriba un hilo');
select pg_temp.igual((select count(*) from public.bitacora_lista() where accion = 'ágora: publicado' and detalle ->> 'antes' = 'pendiente'), 1, 'la bitácora anota la aprobación');
select pg_temp.igual((select count(*) from public.bitacora_lista() where accion = 'ágora: rechazado' and detalle ->> 'con_nota' = 'true'), 1, 'la bitácora anota el rechazo');
select pg_temp.igual((select count(*) from public.bitacora_lista() where accion = 'ágora: fijó un debate'), 1, 'la bitácora anota el fijado');
select pg_temp.igual((select count(*) from public.bitacora_lista() where accion like 'ágora:%' and detalle::text like '%techo%'), 0, 'la bitácora no copia el texto de una publicación');
reset role;
reset request.jwt.claim.sub;
reset request.jwt.claims;
set role anon;
select pg_temp.igual((select count(*) from public.agora_hilos), 1, 'el público lee solo el hilo publicado');
select pg_temp.igual((select count(*) from public.agora_hilos where estado <> 'publicado'), 0, 'el público no ve el hilo rechazado');
reset role;
set role service_role;
select pg_temp.igual(jsonb_array_length(public.agora_muro()), 1, 'el muro enseña el hilo aprobado');
select pg_temp.igual((public.agora_muro() -> 0 ? 'nota_admin')::int, 0, 'el muro no lleva la nota de la administración');
select pg_temp.igual((public.agora_estados(array[:ag2]::bigint[], null) -> 'hilos' ->> (:ag2)::text = 'rechazado')::int, 1, 'quien envió sabe que su hilo no se publicó');
select public.agora_anota_replica(format('{"hilo_id":%s,"tipo":"dato","seudonimo":"@Regio_10","contenido":"El art. 2 de la Ley de Ingresos lo fija.","fuente_url":"https://www.diputados.gob.mx/LeyesBiblio/index.htm"}', :ag1)::jsonb) as ar1 \gset
select public.agora_anota_replica(format('{"hilo_id":%s,"seudonimo":"@Bajío.Libre","contenido":"No coincido: falta el saldo."}', :ag1)::jsonb) as ar2 \gset
select pg_temp.igual((select count(*) from public.agora_replicas where estado = 'pendiente'), 2, 'toda réplica nueva entra pendiente');
select pg_temp.igual(jsonb_array_length(public.agora_muro() -> 0 -> 'replicas'), 0, 'el muro no enseña réplicas pendientes');
select pg_temp.debe_fallar(format($$select public.agora_anota_replica('{"hilo_id":%s,"seudonimo":"@Regio_10","contenido":"Llámame al 55 1234 5678"}'::jsonb)$$, :ag1), 'una réplica con un teléfono');
select pg_temp.debe_fallar(format($$select public.agora_anota_replica('{"hilo_id":%s,"tipo":"insulto","seudonimo":"@Regio_10","contenido":"Una réplica cualquiera."}'::jsonb)$$, :ag1), 'un tipo de réplica que no existe');
select pg_temp.igual((public.agora_apoya(:ag1, repeat('a', 64)) ->> 'apoyos')::int, 1, 'un respaldo cuenta');
select pg_temp.igual((public.agora_apoya(:ag1, repeat('a', 64)) ->> 'apoyos')::int, 1, 'la misma huella no respalda dos veces');
select pg_temp.igual((public.agora_apoya(:ag1, repeat('b', 64)) ->> 'apoyos')::int, 2, 'otra huella sí suma');
select pg_temp.igual((public.agora_muro(80, repeat('a', 64)) -> 0 ->> 'mio')::boolean::int, 1, 'el muro dice a cada quien si ya respaldó');
select pg_temp.igual((public.agora_muro(80, repeat('c', 64)) -> 0 ->> 'mio')::boolean::int, 0, 'y a quien no ha respaldado, que no');
select pg_temp.igual((public.agora_apoya(:ag1, repeat('a', 64), true) ->> 'apoyos')::int, 1, 'un respaldo se puede retirar');
select pg_temp.igual((select apoyos from public.agora_hilos where id = :ag1), 1, 'el contador del hilo sigue a los respaldos');
select pg_temp.debe_fallar(format($$select public.agora_apoya(%s, 'no-es-una-huella')$$, :ag1), 'un respaldo con una huella mal formada');
select pg_temp.igual(public.agora_reporta('hilo', :ag1, 'retiro', 'Es mío y quiero retirarlo', repeat('a', 64))::int, 1, 'un reporte ciudadano se guarda');
select pg_temp.igual(public.agora_reporta('hilo', :ag1, 'spam', null, repeat('a', 64))::int, 0, 'la misma huella no reporta dos veces lo mismo');
select pg_temp.debe_fallar(format($$select public.agora_reporta('hilo', %s, 'me cae mal', null, repeat('b', 64))$$, :ag1), 'un motivo de reporte que no existe');
select pg_temp.debe_fallar(format($$select public.agora_reporta('hilo', %s, 'otro', 'escríbeme a ana@ejemplo.mx', repeat('b', 64))$$, :ag1), 'un reporte con un correo');
select pg_temp.debe_fallar(format($$select public.agora_reporta('replica', %s, 'spam', null, repeat('b', 64))$$, :ar1), 'reportar una réplica que no está en el muro');
select pg_temp.igual((select count(*) from public.agora_hilos where id = :ag1 and estado = 'publicado'), 1, 'un reporte no oculta nada solo');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.igual(jsonb_array_length(public.agora_cola() -> 'reportes'), 1, 'la administración ve el reporte');
select pg_temp.igual((public.agora_cola() -> 'hilos' -> 0 ->> 'reportes')::int + (public.agora_cola() -> 'hilos' -> 1 ->> 'reportes')::int, 1, 'y lo ve junto a su hilo');
select pg_temp.igual((public.agora_modera('replica', :ar1, 'publicado') ->> 'estado' = 'publicado')::int, 1, 'la administración aprueba una réplica');
select (public.agora_cola() -> 'reportes' -> 0 ->> 'id')::bigint as arep \gset
select pg_temp.igual(public.agora_reporte_atiende(:arep)::int, 1, 'la administración atiende un reporte sin mover la publicación');
select pg_temp.debe_fallar(format($$select public.agora_reporte_atiende(%s)$$, :arep), 'atender dos veces el mismo reporte');
reset role;
reset request.jwt.claim.sub;
reset request.jwt.claims;
set role anon;
select pg_temp.igual((select count(*) from public.agora_replicas), 1, 'el público lee solo la réplica publicada');
reset role;
set role service_role;
select pg_temp.igual(jsonb_array_length(public.agora_muro() -> 0 -> 'replicas'), 1, 'el muro enseña la réplica aprobada y no la pendiente');
select pg_temp.igual(public.agora_reporta('replica', :ar1, 'odio', null, repeat('b', 64))::int, 1, 'una réplica publicada se puede reportar');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.igual((public.agora_modera('hilo', :ag1, 'oculto') ->> 'fijado')::boolean::int, 0, 'un hilo que se oculta deja de estar fijado');
select pg_temp.igual(jsonb_array_length(public.agora_cola() -> 'reportes'), 1, 'ocultar el hilo no atiende el reporte de su réplica');
reset role;
reset request.jwt.claim.sub;
reset request.jwt.claims;
set role anon;
select pg_temp.igual((select count(*) from public.agora_hilos), 0, 'un hilo oculto sale del muro');
select pg_temp.igual((select count(*) from public.agora_replicas), 0, 'y sus réplicas publicadas salen con él');
reset role;
set role service_role;
select pg_temp.igual(jsonb_array_length(public.agora_muro()), 0, 'el muro queda vacío al ocultar el hilo');
reset role;
update public.agora_hilos set actualizado_en = now() - interval '7 months' where id = :ag2;
set role service_role;
select public.agora_anota_hilo('{"postura":"pregunta","seudonimo":"@VozCívica","tesis":"¿Quién revisa el Ramo 33 de mi municipio?","contenido":"Busco el documento donde se publica."}'::jsonb) as ag3 \gset
reset role;
select pg_temp.igual((select count(*) from public.agora_hilos where id = :ag2), 0, 'un hilo rechazado hace más de 6 meses se borra');
select pg_temp.igual((select count(*) from public.agora_hilos where id = :ag1), 1, 'uno oculto hace poco sigue en la base');

-- ---------------------------------------------------------------- Ronda 72: las alertas por correo
-- Los correos de ejemplo son inventados (dominio ejemplo.mx).
set role anon;
select pg_temp.debe_fallar($$select * from public.suscriptores_alertas$$, 'el público no lee las suscripciones');
select pg_temp.debe_fallar($$insert into public.suscriptores_alertas (correo, temas, token_baja) values ('ana@ejemplo.mx', '{fiscal}', repeat('a', 48))$$, 'el público no se anota directo en la tabla');
select pg_temp.debe_fallar($$select public.alertas_alta('ana@ejemplo.mx', '{fiscal}')$$, 'el público no llama al alta sin pasar por la función');
select pg_temp.debe_fallar($$select public.alertas_baja(repeat('a', 48))$$, 'ni a la baja');
select pg_temp.debe_fallar($$select public.alertas_conteo()$$, 'ni al conteo');
select pg_temp.debe_fallar($$select public.pendientes_admin()$$, 'ni a los pendientes de la administración');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.debe_fallar($$select * from public.suscriptores_alertas$$, 'la administración tampoco lee los correos');
select pg_temp.debe_fallar($$select public.alertas_alta('ana@ejemplo.mx', '{fiscal}')$$, 'ni anota a nadie');
select pg_temp.igual((public.alertas_conteo() ->> 'activas')::int, 0, 'la administración ve el conteo: nadie al empezar');
reset role;
reset request.jwt.claim.sub;
reset request.jwt.claims;
set role service_role;
select public.alertas_alta(' Ana.Perez@Ejemplo.MX ', '{fiscal,noticiero,fiscal}') as al1 \gset
select pg_temp.igual((:'al1'::jsonb ->> 'estado' = 'nueva')::int, 1, 'una suscripción nueva pide su correo de confirmación');
select (:'al1'::jsonb ->> 'token') as alt1 \gset
select pg_temp.igual((select count(*) from public.suscriptores_alertas where correo = 'ana.perez@ejemplo.mx' and not activo and temas = '{fiscal,noticiero}'), 1, 'nace inactiva, en minúsculas y con sus temas sin repetir');
select pg_temp.igual((public.alertas_alta('ana.perez@ejemplo.mx', '{fiscal}') ->> 'estado' = 'espera')::int, 1, 'no se le manda otro correo antes de 10 minutos');
select pg_temp.debe_fallar($$select public.alertas_alta('no-es-un-correo', '{fiscal}')$$, 'algo que no es un correo');
select pg_temp.debe_fallar($$select public.alertas_alta('luis@ejemplo.mx', '{deportes}')$$, 'un tema que no existe');
select pg_temp.debe_fallar($$select public.alertas_alta('luis@ejemplo.mx', '{}')$$, 'una suscripción sin temas');
select pg_temp.igual(public.alertas_confirma(repeat('f', 48))::int, 0, 'una llave que no existe no confirma nada');
select pg_temp.igual(public.alertas_confirma('no-es-una-llave')::int, 0, 'ni una mal formada');
select pg_temp.igual(public.alertas_confirma(:'alt1')::int, 1, 'la liga del correo confirma');
select pg_temp.igual((select count(*) from public.suscriptores_alertas where activo), 1, 'y la suscripción queda activa');
select pg_temp.igual((public.alertas_alta('ana.perez@ejemplo.mx', '{antilavado}') ->> 'estado' = 'activa')::int, 1, 'quien ya confirmó solo cambia sus temas');
select pg_temp.igual((select count(*) from public.suscriptores_alertas where temas = '{antilavado}' and activo and token_baja = :'alt1'), 1, 'sin perder su llave de baja');
select public.alertas_alta('luis@ejemplo.mx', '{auditorias}') ->> 'token' as alt2 \gset
reset role;
update public.suscriptores_alertas set creado_en = now() - interval '11 minutes' where correo = 'luis@ejemplo.mx';
set role service_role;
select public.alertas_alta('luis@ejemplo.mx', '{auditorias,fiscal}') as al3 \gset
select pg_temp.igual((:'al3'::jsonb ->> 'estado' = 'reenvio')::int, 1, 'pasados 10 minutos se vuelve a mandar');
select pg_temp.igual((:'al3'::jsonb ->> 'token' <> :'alt2')::int, 1, 'con una llave nueva');
select pg_temp.igual(public.alertas_confirma(:'alt2')::int, 0, 'la llave anterior ya no sirve');
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.igual((public.alertas_conteo() ->> 'activas')::int, 1, 'el conteo dice una activa');
select pg_temp.igual((public.alertas_conteo() ->> 'por_confirmar')::int, 1, 'y una por confirmar');
select pg_temp.igual((public.alertas_conteo() -> 'temas' ->> 'antilavado')::int, 1, 'con sus temas');
select pg_temp.igual((public.alertas_conteo()::text !~ '@')::int, 1, 'y ningún correo');
reset role;
reset request.jwt.claim.sub;
reset request.jwt.claims;
update public.suscriptores_alertas set creado_en = now() - interval '8 days';
set role service_role;
select public.alertas_alta('eva@ejemplo.mx', '{noticiero}') ->> 'token' as alt4 \gset
select pg_temp.igual((select count(*) from public.suscriptores_alertas where correo = 'luis@ejemplo.mx'), 0, 'lo que no se confirma en 7 días se borra');
select pg_temp.igual((select count(*) from public.suscriptores_alertas where correo = 'ana.perez@ejemplo.mx' and activo), 1, 'lo confirmado se queda');
select pg_temp.igual(public.alertas_baja(:'alt1')::int, 1, 'la baja en un clic funciona');
select pg_temp.igual((select count(*) from public.suscriptores_alertas where correo = 'ana.perez@ejemplo.mx'), 0, 'y borra el renglón entero');
select pg_temp.igual(public.alertas_baja(:'alt1')::int, 0, 'una segunda baja ya no encuentra nada');
select pg_temp.igual(public.alertas_baja(:'alt4')::int, 1, 'una suscripción sin confirmar también se puede borrar');
select pg_temp.igual((public.pendientes_admin() ? 'redaccion' and public.pendientes_admin() ? 'agora')::int, 1, 'los pendientes de la administración son dos conteos');
select pg_temp.igual((public.pendientes_admin() ->> 'redaccion')::int, (select count(*)::int from public.noticiero_notas where estado = 'borrador'), 'los borradores de Redacción');
select pg_temp.igual((public.pendientes_admin() ->> 'agora')::int, (select count(*)::int from public.agora_hilos where estado = 'pendiente') + (select count(*)::int from public.agora_replicas where estado = 'pendiente'), 'y lo pendiente del Ágora');
reset role;

-- ---------------------------------------------------------------------------
-- Ronda 86: cuentas, billetera en la nube y pagos con Mercado Pago (modo pruebas).
-- ---------------------------------------------------------------------------
insert into auth.users values
  ('00000000-0000-0000-0000-0000000000b1', 'ana@ejemplo.mx'),
  ('00000000-0000-0000-0000-0000000000b2', 'luis@ejemplo.mx'),
  ('00000000-0000-0000-0000-0000000000b3', 'eva@ejemplo.mx');
select valor as bien from public.billetera_tabla where clave = 'bienvenida' \gset
select valor as cpreg from public.billetera_tabla where clave = 'pregunta' \gset
select valor as cinsp from public.billetera_tabla where clave = 'inspector' \gset
-- Un código piloto con 100 tokens y dos usos, y el pase de quien lo canjeó sin cuenta.
insert into public.codigos (codigo, duracion, usos_max, tokens) values ('PAGS2345', interval '30 days', 2, 100);
set role service_role;
select (public.canjear_codigo('PAGS2345')) ->> 'pase' as bpase \gset
reset role;

set role anon;
select pg_temp.debe_fallar($$select * from public.cuentas_billetera$$, 'que el público lea las billeteras');
select pg_temp.debe_fallar($$select * from public.movimientos_tokens$$, 'ni los movimientos');
select pg_temp.debe_fallar($$select * from public.pagos_mp$$, 'ni los pagos');
select pg_temp.debe_fallar($$select * from public.billetera_tabla$$, 'ni la tabla de costos');
select pg_temp.debe_fallar($$select public.billetera_abre(500, null)$$, 'ni abra una billetera sin sesión');
select pg_temp.debe_fallar($$select public.billetera_cobra('pregunta', 'pregunta:abc')$$, 'ni cobre');
select pg_temp.debe_fallar($$select public.billetera_acredita_pago(gen_random_uuid(), '123', 100)$$, 'ni acredite un pago');
reset role;

-- Ana abre su cuenta: su navegador decía 5,000 tokens, pero su pase solo canjeó un código de 100.
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000b1';
select pg_temp.igual((public.billetera_abre(5000, :'bpase') ->> 'saldo')::int, :bien + 100, 'la conciliación llega a la bienvenida más su código, no a lo que diga el navegador');
select pg_temp.igual((public.billetera_abre(5000, :'bpase') ->> 'saldo')::int, :bien + 100, 'y es una sola vez: abrir de nuevo no suma nada');
select pg_temp.igual((select count(*) from public.movimientos_tokens where tipo = 'conciliacion_local'), 1, 'con un solo movimiento de conciliación');
select pg_temp.igual((select count(*) from public.cuentas_billetera where conciliado_local), 1, 'y la cuenta queda marcada como conciliada');
-- No puede escribir su saldo ni sus movimientos.
select pg_temp.debe_fallar($$update public.cuentas_billetera set saldo_tokens = 99999$$, 'que una cuenta se ponga saldo');
select pg_temp.debe_fallar($$insert into public.cuentas_billetera (user_id, saldo_tokens) values ('00000000-0000-0000-0000-0000000000b1', 5)$$, 'ni cree un renglón de saldo');
select pg_temp.debe_fallar($$delete from public.cuentas_billetera$$, 'ni lo borre');
select pg_temp.debe_fallar($$insert into public.movimientos_tokens (user_id, tipo, delta, saldo_despues) values ('00000000-0000-0000-0000-0000000000b1', 'recarga_mp', 1000, 1000)$$, 'ni se apunte una recarga');
select pg_temp.debe_fallar($$update public.movimientos_tokens set delta = 1$$, 'ni cambie un movimiento');
select pg_temp.debe_fallar($$delete from public.movimientos_tokens$$, 'ni borre un movimiento');
select pg_temp.debe_fallar($$insert into public.pagos_mp (user_id, producto_id, tipo_flujo, monto_mxn, modo_prueba) values ('00000000-0000-0000-0000-0000000000b1', 't100', 'preference', 1, true)$$, 'ni se invente un pago');
select pg_temp.debe_fallar($$select public.billetera_apunta('00000000-0000-0000-0000-0000000000b1', 'recarga_mp', 500)$$, 'ni llame a la función interna que apunta');
select pg_temp.debe_fallar($$select public.billetera_acredita_pago(gen_random_uuid(), '123', 100)$$, 'ni acredite un pago');
select pg_temp.debe_fallar($$select public.pagos_resumen()$$, 'ni vea el resumen de la administración');
-- Cobrar: el costo sale de la tabla, la misma huella no se cobra dos veces y sin saldo no se descuenta.
select pg_temp.igual((public.billetera_cobra('pregunta', 'pregunta:abc') ->> 'saldo')::int, :bien + 100 - :cpreg, 'una pregunta gasta lo de la tabla');
select pg_temp.igual((public.billetera_cobra('pregunta', 'pregunta:abc') ->> 'saldo')::int, :bien + 100 - :cpreg, 'la misma pregunta no se cobra dos veces');
select pg_temp.igual((public.billetera_devuelve('pregunta', 'pregunta:abc') ->> 'saldo')::int, :bien + 100, 'lo que no se contestó se devuelve');
select pg_temp.igual((public.billetera_devuelve('pregunta', 'pregunta:abc') ->> 'ok' = 'false')::int, 1, 'una sola vez');
select pg_temp.igual((public.billetera_devuelve('pregunta', 'pregunta:nunca') ->> 'ok' = 'false')::int, 1, 'y nunca lo que no se pagó');
select pg_temp.debe_fallar($$select public.billetera_cobra('regalo', null)$$, 'una acción que no está en la tabla');
select pg_temp.debe_fallar($$select public.billetera_cobra('bienvenida', null)$$, 'ni la bienvenida como si fuera una acción');
reset role;
reset request.jwt.claim.sub;

-- Luis abre otra cuenta con el MISMO pase (el navegador de Ana): el código ya pasó a una cuenta y no se duplica.
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000b2';
select pg_temp.igual((public.billetera_abre(5000, :'bpase') ->> 'saldo')::int, :bien, 'el mismo pase no da el código a una segunda cuenta');
select pg_temp.igual((public.billetera_abre(null, null) ->> 'saldo')::int, :bien, 'sin pase ni saldo local nace con la bienvenida');
select pg_temp.igual((select count(*) from public.cuentas_billetera), 1, 'cada quien ve solo su billetera');
select pg_temp.igual((select count(*) from public.movimientos_tokens where user_id <> '00000000-0000-0000-0000-0000000000b2'), 0, 'y solo sus movimientos');
-- Sin saldo no se cobra: Luis gasta hasta que no alcanza.
select public.billetera_cobra('inspector', 'inspector:a') \g /dev/null
select public.billetera_cobra('inspector', 'inspector:b') \g /dev/null
select pg_temp.igual((public.billetera_cobra('inspector', 'inspector:c') ->> 'motivo' = 'saldo')::int, 1, 'sin saldo suficiente no se cobra');
select pg_temp.igual((select saldo_tokens from public.cuentas_billetera), :bien - 2 * :cinsp, 'y el saldo no baja de lo que tenía');
reset role;
reset request.jwt.claim.sub;

-- Un código canjeado después, con la sesión abierta, pasa entero y una sola vez.
set role service_role;
select public.canjear_codigo('PAGS2345', :'bpase') \g /dev/null
select (public.canjear_codigo('PAGS2345')) ->> 'pase' as bpase2 \gset
reset role;
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000b2';
select pg_temp.igual((public.billetera_abre(null, :'bpase2') ->> 'saldo')::int, :bien - 2 * :cinsp + 100, 'el código canjeado con sesión pasa entero a la cuenta');
select pg_temp.igual((public.billetera_abre(null, :'bpase2') ->> 'saldo')::int, :bien - 2 * :cinsp + 100, 'una sola vez');
reset role;
reset request.jwt.claim.sub;

-- La renovación del plan Libre: al cambiar el mes, quien tiene menos vuelve a la bienvenida; a nadie se le resta.
update public.cuentas_billetera set libre_renovado_mes = '2026-01', saldo_tokens = 3 where user_id = '00000000-0000-0000-0000-0000000000b2';
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000b2';
select pg_temp.igual((public.billetera_abre(null, null) ->> 'saldo')::int, :bien, 'al cambiar el mes vuelve a la bienvenida');
reset request.jwt.claim.sub;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000b1';
reset role;
update public.cuentas_billetera set libre_renovado_mes = '2026-01' where user_id = '00000000-0000-0000-0000-0000000000b1';
set role authenticated;
select pg_temp.igual((public.billetera_abre(null, null) ->> 'saldo')::int, :bien + 100, 'y a quien tiene más no se le resta');
reset role;
reset request.jwt.claim.sub;

-- Los pagos: solo la llave de servicio los anota y los acredita, y el mismo pago reenviado acredita una vez.
set role service_role;
insert into public.pagos_mp (user_id, producto_id, tipo_flujo, monto_mxn, modo_prueba)
  values ('00000000-0000-0000-0000-0000000000b3', 't100', 'preference', 149, true) returning id as bint \gset
select pg_temp.igual((public.billetera_acredita_pago(:'bint', '900100', 100) ->> 'saldo')::int, 100, 'un pago aprobado acredita sus tokens, aunque la cuenta no se hubiera abierto');
select pg_temp.igual((public.billetera_acredita_pago(:'bint', '900100', 100) ->> 'repetido' = 'true')::int, 1, 'el mismo pago reenviado no acredita otra vez');
select pg_temp.igual((public.billetera_acredita_pago(:'bint', '900100', 100) ->> 'repetido' = 'true')::int, 1, 'ni a la tercera');
select pg_temp.igual((select saldo_tokens from public.cuentas_billetera where user_id = '00000000-0000-0000-0000-0000000000b3'), 100, 'el saldo quedó con una sola acreditación');
select pg_temp.igual((select tokens_acreditados from public.pagos_mp where id = :'bint'), 100, 'y el pago dice lo que acreditó');
select pg_temp.igual((public.billetera_acredita_pago(gen_random_uuid(), '900200', 100) ->> 'motivo' = 'sin_intento')::int, 1, 'un pago sin intento registrado no acredita nada');
select pg_temp.debe_fallar($$select public.billetera_acredita_pago(gen_random_uuid(), '900300', 0)$$, 'un pago sin tokens');
select pg_temp.debe_fallar($$select public.billetera_acredita_pago(gen_random_uuid(), 'x; drop', 10)$$, 'un identificador mal formado');
insert into public.pagos_mp (user_id, producto_id, tipo_flujo, monto_mxn, modo_prueba)
  values ('00000000-0000-0000-0000-0000000000b3', 'pro', 'preapproval', 149, true) returning id as bsus \gset
select public.billetera_acredita_pago(:'bsus', '900400', 150) \g /dev/null
select pg_temp.igual((select count(*) from public.cuentas_billetera where user_id = '00000000-0000-0000-0000-0000000000b3' and plan_activo = 'pro' and plan_vence_en > now() + interval '27 days'), 1, 'el cobro de un plan lo deja activo por un mes');
select pg_temp.igual((select count(*) from public.movimientos_tokens where tipo = 'suscripcion_mp' and pago_externo_id = 'mp:900400'), 1, 'con su movimiento de suscripción');
select pg_temp.debe_fallar($$update public.movimientos_tokens set delta = 1$$, 'ni la llave de servicio cambia el libro');
select pg_temp.debe_fallar($$delete from public.movimientos_tokens$$, 'ni lo borra');
reset role;
-- Eva abre su cuenta después de pagar: recibe su bienvenida encima de lo que compró.
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000b3';
select pg_temp.igual((public.billetera_abre(null, null) ->> 'saldo')::int, 250 + :bien, 'quien pagó antes de abrir su cuenta recibe además la bienvenida');
select pg_temp.igual((select count(*) from public.pagos_mp), 2, 'y ve solo sus pagos');
reset role;
reset request.jwt.claim.sub;
-- La administración ve el resumen, sin correos.
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.igual((public.pagos_resumen() ->> 'cuentas')::int, 3, 'la administración ve cuántas cuentas hay');
select pg_temp.igual((public.pagos_resumen()::text !~ '@')::int, 1, 'y ningún correo');
set request.jwt.claims = '{"aal":"aal1"}';
select pg_temp.debe_fallar($$select public.pagos_resumen()$$, 'sin el segundo factor no hay resumen');
reset role;
reset request.jwt.claim.sub;
reset request.jwt.claims;
-- La baja: al borrarse la cuenta se van su saldo y su libro; el pago se queda sin dueño.
delete from auth.users where id = '00000000-0000-0000-0000-0000000000b3';
select pg_temp.igual((select count(*) from public.movimientos_tokens where user_id = '00000000-0000-0000-0000-0000000000b3'), 0, 'la baja de la cuenta borra su libro');
select pg_temp.igual((select count(*) from public.pagos_mp where user_id is null), 2, 'y el registro del pago se queda, sin la cuenta');


-- Ronda 104. La Tesorería (20261219000001_tesoreria.sql): solo la administración con dos factores lee o escribe.
-- Los renglones de esta prueba son de mentira (un proveedor y un importe redondos): ningún movimiento real vive aquí.
select count(*) as bit0 from public.bitacora_admin where accion like 'tesorería:%' \gset
set role authenticated;
set request.jwt.claim.sub = '00000000-0000-0000-0000-0000000000ad';
set request.jwt.claims = '{"aal":"aal2"}';
insert into public.tesoreria_movimientos (fecha, tipo, proveedor_cliente, concepto, moneda, monto_original, tipo_cambio, subtotal_mxn, iva_mxn, total_mxn)
  values ('2026-01-15', 'gasto', 'Proveedor de prueba', 'Renglón de prueba', 'USD', 10, 20, 200, 0, 200),
         ('2026-02-01', 'ingreso', 'Público en general', 'Renglón de prueba', 'MXN', 100, 1, 100, 16, 116);
select pg_temp.igual((select count(*) from public.tesoreria_movimientos), 2, 'la administración con dos factores ve sus movimientos');
select pg_temp.igual((select count(*) from public.tesoreria_movimientos where comprobante = 'PENDIENTE' and estatus = 'ESTIMADO' and deducible_isr = 'REVISAR'), 2, 'un movimiento nace estimado, sin comprobante y por revisar');
update public.tesoreria_movimientos set estatus = 'CONFIRMADO' where tipo = 'ingreso';
select pg_temp.debe_fallar($$insert into public.tesoreria_movimientos (fecha, tipo) values ('2026-01-01', 'otro')$$, 'un tipo que no es gasto ni ingreso');
select pg_temp.debe_fallar($$insert into public.tesoreria_movimientos (fecha, tipo, moneda) values ('2026-01-01', 'gasto', 'EUR')$$, 'una moneda que no es USD ni MXN');
select pg_temp.debe_fallar($$insert into public.tesoreria_movimientos (fecha, tipo, comprobante) values ('2026-01-01', 'gasto', 'TICKET')$$, 'un comprobante fuera de la lista');
select pg_temp.debe_fallar($$insert into public.tesoreria_movimientos (fecha, tipo, total_mxn) values ('2026-01-01', 'gasto', -1)$$, 'un total negativo');
select pg_temp.debe_fallar($$insert into public.tesoreria_movimientos (fecha, tipo, moneda, tipo_cambio) values ('2026-01-01', 'gasto', 'MXN', 18)$$, 'un movimiento en pesos con tipo de cambio');
select pg_temp.igual((select count(*) from public.tesoreria_cobros(null)), 2, 'la administración consulta los cobros aprobados (los dos de la prueba de pagos)');
select pg_temp.igual((select count(*) from public.tesoreria_cobros(null) where monto_mxn > 0 and fecha is not null), 2, 'cada cobro con su fecha y su monto');
select pg_temp.igual((select count(*) from public.pagos_mp), 0, 'sin que la administración lea la tabla de pagos de otras cuentas');
select pg_temp.igual((select count(*) from public.tesoreria_cobros(1999)), 0, 'y ninguno de un año sin cobros');
-- Con un solo factor, la administración no ve ni escribe nada.
set request.jwt.claims = '{"aal":"aal1"}';
select pg_temp.igual((select count(*) from public.tesoreria_movimientos), 0, 'movimientos que ve la administración con un solo factor');
select pg_temp.debe_fallar($$insert into public.tesoreria_movimientos (fecha, tipo) values ('2026-03-01', 'gasto')$$, 'que la administración con un solo factor registre un movimiento');
select pg_temp.debe_fallar($$select * from public.tesoreria_cobros(null)$$, 'que consulte los cobros sin el segundo factor');
-- Una cuenta común, aun con dos factores: nada.
set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
set request.jwt.claims = '{"aal":"aal2"}';
select pg_temp.igual((select count(*) from public.tesoreria_movimientos), 0, 'movimientos que ve una cuenta común');
select pg_temp.debe_fallar($$insert into public.tesoreria_movimientos (fecha, tipo) values ('2026-03-01', 'gasto')$$, 'que una cuenta común registre un movimiento');
update public.tesoreria_movimientos set notas = 'x';
delete from public.tesoreria_movimientos;
select pg_temp.debe_fallar($$select * from public.tesoreria_cobros(null)$$, 'que una cuenta común consulte los cobros');
reset role;
reset request.jwt.claim.sub;
reset request.jwt.claims;
select pg_temp.igual((select count(*) from public.tesoreria_movimientos where notas = ''), 2, 'una cuenta común no cambió ni borró nada');
-- El público: sin permiso sobre la tabla ni sobre la función.
set role anon;
select pg_temp.debe_fallar($$select count(*) from public.tesoreria_movimientos$$, 'que el público lea la tesorería');
select pg_temp.debe_fallar($$insert into public.tesoreria_movimientos (fecha, tipo) values ('2026-03-01', 'gasto')$$, 'que el público registre un movimiento');
select pg_temp.debe_fallar($$delete from public.tesoreria_movimientos$$, 'que el público borre la tesorería');
select pg_temp.debe_fallar($$select * from public.tesoreria_cobros(null)$$, 'que el público consulte los cobros');
reset role;
-- La Bitácora: el acto y cuántos, sin montos ni nombres.
select pg_temp.igual((select count(*) from public.bitacora_admin where accion like 'tesorería:%') - :bit0, 2, 'el alta y el cambio quedaron en la Bitácora');
select pg_temp.igual((select count(*) from public.bitacora_admin where accion = 'tesorería: alta' and detalle = '{"movimientos": 2}'::jsonb), 1, 'el alta dice cuántos movimientos');
select pg_temp.igual((select count(*) from public.bitacora_admin where accion like 'tesorería:%' and (detalle::text ~* 'prueba|general' or detalle::text ~ '\d{3}')), 0, 'y ningún monto, proveedor ni concepto');
delete from public.tesoreria_movimientos;

\echo 'Todas las pruebas de permisos pasaron.'
