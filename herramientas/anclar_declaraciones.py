#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ancla las reglas de las declaraciones patrimoniales y de intereses (Ronda 103, 19-12-2026, encargo del autor).

Escribe `docs/patrimonial/declaraciones.json`. Cada cita se RECORTA del texto del PDF vigente de la Cámara de Diputados
guardado con su huella en `investigaciones/leyes/` (de «ini» a «fin»): ninguna se teclea. Lo que se escribe aquí es qué
artículo se ancla y su explicación en corto (nuestra); `evolucion_patrimonial.py --prueba` vuelve a buscar cada cita,
palabra por palabra, y revisa la huella de cada PDF.

    python3 herramientas/anclar_declaraciones.py     # a mano; pide pdftotext (poppler)

Si la LGRA o la Constitución se reforman: se vuelve a bajar su PDF de https://www.diputados.gob.mx/LeyesBiblio/, se corre
esto, se actualiza su renglón en investigaciones/leyes/README.md y se regenera el sitio. Si un artículo cambió de forma,
el programa se detiene y dice cuál.
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fiscal_2027 as fb
R = fb.RAIZ
F = {
    'CPEUM': ('Constitución Política de los Estados Unidos Mexicanos', 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf'),
    'LGRA': ('Ley General de Responsabilidades Administrativas', 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LGRA.pdf'),
}
T, fuentes = {}, {}
for k, (n, u) in F.items():
    ruta = os.path.join(R, 'investigaciones', 'leyes', k + '.pdf')
    crudo = subprocess.run(['pdftotext', '-layout', ruta, '-'], capture_output=True, check=True).stdout.decode()
    ref = re.search(r'Última [Rr]eforma (?:publicada )?DOF (\d{2}-\d{2}-\d{4})', crudo).group(1)
    T[k] = fb.texto(ruta)
    fuentes[k] = {'nombre': n, 'publicacion': 'texto vigente, última reforma DOF ' + ref, 'reforma': ref, 'url': u, 'archivo': 'investigaciones/leyes/%s.pdf' % k, 'sha256': fb.sha(ruta)}

datos, mal = [], []


def d(i, f, art, concepto, ini, fin, desde=None):
    """La cita va de la primera aparición de «ini» (después de «desde», si se da) hasta el primer «fin» que le sigue."""
    t = T[f]
    p0 = t.find(desde) if desde else 0
    a = t.find(ini, max(p0, 0))
    b = t.find(fin, a) if a >= 0 else -1
    if p0 < 0 or a < 0 or b < 0:
        mal.append('%s: no encontré %s' % (i, 'desde' if p0 < 0 else 'ini' if a < 0 else 'fin'))
        return
    cita = t[a:b + len(fin)]
    if len(cita) > 1200 or re.search(r'(reformad|adicionad|recorrid|derogad)[oa]s? DOF|Fe de erratas', cita):
        mal.append('%s: la cita trae una anotación de reforma o es muy larga (%d): …%s' % (i, len(cita), cita[-160:]))
    datos.append({'id': i, 'fuente': f, 'articulo': art, 'concepto': concepto, 'estado': 'oficial', 'cita': cita})


# ------------------------------------------------------------------ quién declara y qué es público
d('obligacion-constitucional', 'CPEUM', 'Art. 108, último párrafo', 'La Constitución obliga a las personas servidoras públicas a presentar su declaración patrimonial y de intereses',
  'Los servidores públicos a que se refiere el presente artículo estarán obligados a presentar', 'en los términos que determine la ley.')
d('obligacion-lgra', 'LGRA', 'Art. 32', 'Quién declara: todas las personas servidoras públicas, bajo protesta de decir verdad, ante su Secretaría o su órgano interno de control',
  'Estarán obligados a presentar las declaraciones de situación patrimonial y de intereses', 'en los términos previstos en la presente Ley.', desde='Artículo 32.')
d('publicidad', 'LGRA', 'Art. 29', 'Las declaraciones son públicas, salvo los rubros que afecten la vida privada o los datos personales; por eso se consultan en versión pública',
  'Las declaraciones patrimoniales y de intereses serán públicas', 'queden en resguardo de las autoridades competentes.', desde='Artículo 29.')
d('plataforma', 'LGRA', 'Art. 26', 'Dónde vive el sistema: en la Plataforma Digital Nacional, que lleva la Secretaría Ejecutiva del Sistema Nacional Anticorrupción',
  'La Secretaría Ejecutiva del Sistema Nacional Anticorrupción, llevará el sistema de evolución patrimonial', 'del Sistema Nacional Anticorrupción.', desde='Artículo 26.')
d('datos-publicos', 'LGRA', 'Art. 27, tercer párrafo', 'En ese sistema se inscriben los datos públicos de quienes están obligados a declarar',
  'En el sistema de evolución patrimonial, de declaración de intereses y de constancias de presentación de la declaración fiscal de la Plataforma digital nacional, se inscribirán', 'declaraciones de situación patrimonial y de intereses.', desde='Artículo 27.')
# ------------------------------------------------------------------ cuándo se declara
d('plazos', 'LGRA', 'Art. 33, fracciones I a III', 'Los tres momentos: la declaración inicial, la de modificación cada mes de mayo y la de conclusión del encargo',
  'La declaración de situación patrimonial deberá presentarse en los siguientes plazos:', 'siguientes a la conclusión.', desde='Artículo 33.')
d('intereses', 'LGRA', 'Art. 46, primer párrafo', 'Quien presenta la declaración patrimonial presenta también la de intereses',
  'Se encuentran obligados a presentar declaración de intereses', 'en términos de esta Ley.', desde='Artículo 46.')
# ------------------------------------------------------------------ quién revisa la evolución del patrimonio
d('verificacion', 'LGRA', 'Art. 30', 'Quién revisa: las Secretarías y los órganos internos de control verifican al azar las declaraciones y la evolución del patrimonio',
  'Las Secretarías y los Órganos internos de control, según sea el caso, deberán realizar una verificación aleatoria', 'iniciarán la investigación que corresponda.', desde='Artículo 30.')
d('investigacion', 'LGRA', 'Art. 36', 'Esas mismas autoridades pueden investigar o auditar la evolución del patrimonio de quien declara',
  'Las Secretarías y los Órganos internos de control, estarán facultadas', 'la evolución del patrimonio de los Declarantes.', desde='Artículo 36.')
d('aclaracion', 'LGRA', 'Art. 37, primer párrafo', 'Si el patrimonio crece más de lo que explica la remuneración, la autoridad pide que se aclare el origen; si no se justifica, integra el expediente y, en su caso, denuncia',
  'En los casos en que la declaración de situación patrimonial del Declarante refleje un incremento', 'ante el Ministerio Público.', desde='Artículo 37.')
d('ocultamiento', 'LGRA', 'Art. 60', 'La falta grave de enriquecimiento oculto u ocultamiento de conflicto de interés: faltar a la verdad en las declaraciones para ocultar un incremento o un conflicto',
  'Incurrirá en enriquecimiento oculto u ocultamiento de Conflicto de Interés', 'o un Conflicto de Interés.', desde='Artículo 60.')
# ------------------------------------------------------------------ el tope de la remuneración (que no es un tope al patrimonio)
d('tope-remuneracion', 'CPEUM', 'Art. 127, fracción II', 'El tope constitucional es a la remuneración del cargo, no al patrimonio: nadie en el servicio público gana más que la persona titular del Ejecutivo Federal',
  'Ninguna persona servidora pública podrá recibir remuneración, en términos de la fracción anterior', 'en el presupuesto correspondiente.')

if mal:
    print('\n'.join(mal))
    sys.exit(1)
for x in datos:   # la cita está, palabra por palabra, en el texto del PDF
    assert fb.norma(x['cita']) in T[x['fuente']], x['id']
assert len({x['id'] for x in datos}) == len(datos)
sal = os.path.join(R, 'docs', 'patrimonial', 'declaraciones.json')
os.makedirs(os.path.dirname(sal), exist_ok=True)
json.dump({'nota': 'Reglas de las declaraciones patrimoniales y de intereses (Ronda 103). Cada dato lleva la cita textual de su artículo, recortada del texto vigente de la Cámara de Diputados guardado con su huella; herramientas/evolucion_patrimonial.py --prueba la vuelve a buscar palabra por palabra.',
           'corte': '2026-12-19', 'fuentes': fuentes, 'datos': datos}, open(sal, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(sal, 'a').write('\n')
print(len(datos), 'datos')
for x in datos:
    print('-', x['id'], '|', x['articulo'], '|', len(x['cita']), '|', x['cita'][:70], '…', x['cita'][-50:])
