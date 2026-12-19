#!/usr/bin/env python3
"""Prueba de la hoja privada «Tesorería» (Ronda 104). Corre en revision.py, con Node y sin red.

    python3 herramientas/prueba_tesoreria.py

Revisa cuatro cosas:
  1. Que las columnas, su orden y sus valores permitidos sean los mismos en la tabla (la migración) y en TESORERIA de
     acceso.py, que es el catálogo que recibe el navegador y el encabezado del CSV.
  2. Que la tabla solo abra con es_admin(): una sola política, para todo, sin permiso para el público.
  3. Que las cuentas del navegador (assets/auditor/js/tesoreria.js) den lo mismo que una cuenta gemela escrita aquí,
     con movimientos de mentira hechos al azar, y que el CSV vaya y vuelva sin perder un acento, una coma ni una comilla.
  4. Que ningún movimiento viva en el repositorio ni la hoja salga en otra página.

Los movimientos de esta prueba se inventan al correrla: ninguno es real y ninguno se guarda.
"""
import glob
import json
import os
import random
import re
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'herramientas'))
MIGRACION = os.path.join(RAIZ, 'supabase', 'migrations', '20261219000001_tesoreria.sql')
GUION = os.path.join(RAIZ, 'assets', 'auditor', 'js', 'tesoreria.js')


def falla(msg):
    raise SystemExit('prueba_tesoreria.py: ' + msg)


def tabla():
    """Las columnas de la tabla, en su orden, y los valores de cada «check … in (…)»."""
    sql = open(MIGRACION, encoding='utf-8').read()
    m = re.search(r'create table public\.tesoreria_movimientos \((.*?)\n\);', sql, re.S)
    if not m:
        falla('no encuentro la tabla tesoreria_movimientos en la migración')
    cols, ops, largos = [], {}, {}
    for linea in m.group(1).splitlines():
        linea = linea.strip()
        if not linea or linea.startswith('--') or linea.startswith('constraint'):
            continue
        nombre = linea.split()[0]
        cols.append(nombre)
        o = re.search(r"check \(%s in \(([^)]*)\)\)" % nombre, linea)
        if o:
            ops[nombre] = re.findall(r"'([^']*)'", o.group(1))
        lg = re.search(r'char_length\(%s\) <= (\d+)' % nombre, linea)
        if lg:
            largos[nombre] = int(lg.group(1))
    return sql, cols, ops, largos


def r2(x):
    return Decimal(x).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def resumen(movs, anio):
    """La cuenta gemela de resumen() de tesoreria.js, con decimales exactos."""
    c = Decimal(0)
    R = {'n': 0, 'ingresos': c, 'gastos': c, 'meses': [{'ingresos': c, 'gastos': c, 'n': 0} for _ in range(12)],
         'ded': dict.fromkeys(('cfdi', 'extranjero', 'sin_respaldo', 'revisar', 'no'), c),
         'iva': dict.fromkeys(('trasladado', 'acreditable', 'no_acreditable'), c),
         'ojo': dict.fromkeys(('estimados', 'pendientes', 'sin_rfc', 'descuadre'), 0)}
    for m in movs:
        if int(m['fecha'][:4]) != anio:
            continue
        me = R['meses'][int(m['fecha'][5:7]) - 1]
        tot, sub, iva = r2(m['total_mxn']), r2(m['subtotal_mxn']), r2(m['iva_mxn'])
        R['n'] += 1
        me['n'] += 1
        if m['tipo'] == 'ingreso':
            R['ingresos'] += tot
            me['ingresos'] += tot
            R['iva']['trasladado'] += iva
        else:
            R['gastos'] += tot
            me['gastos'] += tot
            R['iva']['acreditable' if m['acreditable_iva'] == 'SI' else 'no_acreditable'] += iva
            if m['deducible_isr'] == 'SI':
                k = {'CFDI': 'cfdi', 'INVOICE_EXTRANJERO': 'extranjero'}.get(m['comprobante'], 'sin_respaldo')
            else:
                k = 'revisar' if m['deducible_isr'] == 'REVISAR' else 'no'
            R['ded'][k] += sub
        R['ojo']['estimados'] += m['estatus'] == 'ESTIMADO'
        R['ojo']['pendientes'] += m['comprobante'] == 'PENDIENTE'
        R['ojo']['sin_rfc'] += m['comprobante'] == 'RECIBO_SIN_RFC'
        R['ojo']['descuadre'] += abs(tot - sub - iva) > Decimal('0.01')
    f = float
    return {'n': R['n'], 'ingresos': f(R['ingresos']), 'gastos': f(R['gastos']), 'neto': f(R['ingresos'] - R['gastos']),
            'meses': [{'ingresos': f(x['ingresos']), 'gastos': f(x['gastos']), 'neto': f(x['ingresos'] - x['gastos']), 'n': x['n']} for x in R['meses']],
            'ded': {k: f(v) for k, v in R['ded'].items()},
            'iva': dict({k: f(v) for k, v in R['iva'].items()}, balance=f(R['iva']['trasladado'] - R['iva']['acreditable'])),
            'ojo': {k: int(v) for k, v in R['ojo'].items()}}


def inventa(T, n, semilla):
    """Movimientos de mentira, con textos difíciles para el CSV. Los importes salen al azar: no son de nadie."""
    az = random.Random(semilla)
    raros = ['Proveedor «Ñandú», S.A. de C.V.', 'Línea con, coma', 'Dijo "hola"', 'Dos\nrenglones', 'Público en general', '=SUMA(A1)', 'Café; té']
    movs = []
    for i in range(n):
        moneda = az.choice(T['opciones']['moneda'])
        monto = r2(Decimal(az.randrange(1, 900000)) / 100)
        tc = Decimal(1) if moneda == 'MXN' else Decimal(az.randrange(150000, 250000)) / 10000
        sub = r2(monto * tc)
        iva = r2(sub * Decimal(az.choice([0, 0, 8, 16])) / 100)
        total = sub + iva + (Decimal('0.50') if i % 17 == 0 else 0)   # algunos, descuadrados a propósito
        movs.append({
            'id': '%08x-0000-4000-8000-%012x' % (semilla, i), 'fecha': '%d-%02d-%02d' % (az.choice([2026, 2026, 2027]), az.randrange(1, 13), az.randrange(1, 29)),
            'tipo': az.choice(T['opciones']['tipo']), 'categoria': az.choice(raros), 'proveedor_cliente': az.choice(raros), 'concepto': az.choice(raros),
            'moneda': moneda, 'monto_original': float(monto), 'tipo_cambio': float(tc), 'subtotal_mxn': float(sub), 'iva_mxn': float(iva), 'total_mxn': float(total),
            'comprobante': az.choice(T['opciones']['comprobante']), 'deducible_isr': az.choice(T['opciones']['deducible_isr']),
            'acreditable_iva': az.choice(T['opciones']['acreditable_iva']), 'medio_pago': az.choice(['', 'Tarjeta', 'Transferencia']),
            'folio_o_archivo': az.choice(['', 'A-%d' % i, 'factura %d.pdf' % i]), 'estatus': az.choice(T['opciones']['estatus']),
            'notas': az.choice(['', 'con nota', 'áéíóú ñ ü']), 'creado_en': '2026-12-19T12:00:00+00:00'})
    return movs


NODO = r'''
const T = require(process.env.AV_TS); const e = JSON.parse(require('fs').readFileSync(0, 'utf8')); const C = e.C;
const csv = T.escribe(e.movs, C);
const vuelta = T.lee('\ufeff' + csv, C);
const sal = { csv, vuelta, r26: T.resumen(e.movs, 2026), r27: T.resumen(e.movs, 2027), casos: e.casos.map(c => T.lee(c, C)),
  calc: e.calc.map(c => T.calcula(c[0], c[1], c[2], c[3])), fechas: e.fechas.map(T.fecha), numeros: e.numeros.map(T.numero) };
process.stdout.write(JSON.stringify(sal));
'''


def main():
    import acceso
    T = acceso.TESORERIA
    sql, cols, ops, largos = tabla()
    # 1. La tabla y el catálogo dicen lo mismo.
    if cols != T['cols']:
        falla('las columnas de la tabla y las de TESORERIA no son las mismas o no van en el mismo orden:\n  %s\n  %s' % (cols, T['cols']))
    if ops != T['opciones']:
        falla('los valores permitidos de la tabla y los de TESORERIA difieren:\n  %s\n  %s' % (ops, T['opciones']))
    if largos != T['textos']:
        falla('los topes de texto de la tabla y los de TESORERIA difieren:\n  %s\n  %s' % (largos, T['textos']))
    for col, v in T['defecto'].items():
        if not re.search(r"\n\s+%s\s[^\n]*default '%s'" % (col, v), sql):
            falla('el valor por defecto de %s en la tabla no es %s' % (col, v))
    faltan = [v for lista in T['opciones'].values() for v in lista if v not in acceso.TS_ROTULO]
    if faltan:
        falla('a TS_ROTULO le falta el rótulo de: ' + ', '.join(faltan))
    # 2. Solo la administración con dos factores.
    if 'alter table public.tesoreria_movimientos enable row level security' not in sql:
        falla('la tabla no tiene la seguridad por renglón encendida')
    pol = re.findall(r'create policy [^;]* on public\.tesoreria_movimientos\s+([^;]*);', sql)
    if len(pol) != 1 or ' '.join(pol[0].split()) != 'for all using (public.es_admin()) with check (public.es_admin())':
        falla('la tabla debe tener una sola política: for all using (public.es_admin()) with check (public.es_admin())')
    if 'revoke all on public.tesoreria_movimientos from public, anon, authenticated' not in sql or re.search(r'grant [^;]*tesoreria_movimientos[^;]* to [^;]*anon', sql):
        falla('el público (anon) no debe tener ningún permiso sobre la tabla')
    if not re.search(r'tesoreria_cobros[^$]*\$\$\s*begin\s*if not public\.es_admin\(\)', sql) or re.search(r'grant execute on function public\.tesoreria_cobros[^;]*anon', sql):
        falla('tesoreria_cobros() debe revisar es_admin() y no abrirse al público')
    cobros = sql[sql.index('function public.tesoreria_cobros'):]
    if re.search(r'user_id|mp_id|email|insert |update |delete ', cobros.split('$$')[1]):
        falla('tesoreria_cobros() es de solo consulta y no devuelve la cuenta, el correo ni el identificador del pago')
    # 3. Las cuentas del navegador contra la cuenta gemela.
    movs = inventa(T, 240, 104)
    cab = ','.join(T['cols'])
    casos = [
        cab + '\n,15/01/2026,GASTO,,Uno,Algo,usd,"1,234.50",20,,0,,cfdi,si,no,,,confirmado,,',       # Excel: fecha y miles
        cab.replace(',', ';') + '\n;2026-02-30;gasto;;;;;10;;;;;;;;;;;;',                             # fecha imposible
        'fecha,tipo,monto_original\n2026-01-01,gasto,10',                                              # faltan columnas
        cab + '\n,2026-03-01,ingreso,,,,MXN,100,,,16,,,,,,,,,\n,2026-03-02,otro,,,,MXN,1,,,,,,,,,,,,\n,2026-03-03,gasto,,,,USD,5,,,,,,,,,,,,',
    ]
    entrada = {'C': T, 'movs': movs, 'casos': casos, 'calc': [['USD', 10.1, 19.8765, 3.2], ['MXN', 99.995, 7, 0], ['MXN', 0.1, 1, 0.2]],
               'fechas': ['2026-12-19', '19/12/2026', '1/2/2027', '2026-13-01', '31/04/2026', 'hoy'], 'numeros': ['1,234.50', '$ 99', '', 'doce', '-5', '1.5']}
    try:
        r = subprocess.run(['node', '-e', NODO], input=json.dumps(entrada), capture_output=True, text=True, timeout=120, env=dict(os.environ, AV_TS=GUION))
    except FileNotFoundError:
        falla('falta Node para probar tesoreria.js')
    if r.returncode:
        falla('tesoreria.js falló en Node:\n' + r.stderr[-1500:])
    S = json.loads(r.stdout)
    for anio, clave in ((2026, 'r26'), (2027, 'r27')):
        esperado = resumen(movs, anio)
        if S[clave] != esperado:
            dif = [k for k in esperado if S[clave].get(k) != esperado[k]]
            falla('el resumen de %d del navegador no da lo mismo que la cuenta gemela (difiere: %s)' % (anio, ', '.join(dif)))
        if not esperado['n'] or not esperado['ojo']['descuadre']:
            falla('la prueba no ejercitó el año %d' % anio)
    if not S['csv'].startswith('"id","fecha","tipo"') or '\r\n' not in S['csv']:
        falla('el CSV no abre con las columnas en su orden o no usa CRLF')
    if '"\'=SUMA(A1)"' not in S['csv']:
        falla('una celda que empieza con = debe salir con un apóstrofo, para que Excel no la abra como fórmula')
    v = S['vuelta']
    if v['errores'] or v['faltan'] or len(v['movs']) != len(movs):
        falla('el CSV exportado no vuelve a entrar entero: %s' % v['errores'][:3])
    for a, b in zip(movs, v['movs']):
        for c in T['cols']:
            if c == 'creado_en':
                continue
            x, y = a[c], b.get(c)
            if isinstance(x, float):
                bien = abs(x - y) < (1e-6 if c == 'tipo_cambio' else 0.005)
            else:
                bien = (x == y) or (isinstance(x, str) and x.startswith('=') and y == "'" + x)
            if not bien:
                falla('al ir y volver por el CSV cambió %s: %r → %r' % (c, x, y))
    c0, c1, c2, c3 = S['casos']
    m = c0['movs'][0] if c0['movs'] else None
    if not m or (m['fecha'], m['tipo'], m['moneda'], m['monto_original'], m['subtotal_mxn'], m['total_mxn'], m['comprobante'], m['estatus']) != \
            ('2026-01-15', 'gasto', 'USD', 1234.5, 24690.0, 24690.0, 'CFDI', 'CONFIRMADO'):
        falla('un renglón como lo escribe Excel (DD/MM/AAAA, miles con coma, mayúsculas) no se leyó bien: %s' % (m or c0['errores']))
    if c1['movs'] or len(c1['errores']) != 1 or 'fecha' not in c1['errores'][0]['motivo']:
        falla('una fecha imposible debe rechazarse con su línea')
    if c2['movs'] or not c2['faltan']:
        falla('un archivo sin las columnas debe rechazarse entero')
    if len(c3['movs']) != 1 or [e['linea'] for e in c3['errores']] != [3, 4] or c3['movs'][0]['total_mxn'] != 116.0:
        falla('un archivo con renglones malos debe importar los buenos y decir la línea de los malos: %s' % c3['errores'])
    if S['calc'] != [{'tipo_cambio': 19.8765, 'subtotal_mxn': 200.75, 'total_mxn': 203.95}, {'tipo_cambio': 1, 'subtotal_mxn': 100.0, 'total_mxn': 100.0},
                     {'tipo_cambio': 1, 'subtotal_mxn': 0.1, 'total_mxn': 0.3}]:
        falla('calcula() no redondea como debe: %s' % S['calc'])
    if S['fechas'] != ['2026-12-19', '2026-12-19', '2027-02-01', '', '', ''] or S['numeros'] != [1234.5, 99, 0, None, -5, 1.5]:
        falla('la lectura de fechas o de números cambió: %s %s' % (S['fechas'], S['numeros']))
    # 4. Nada de la tesorería en el repositorio ni en otra página.
    sueltos = [os.path.relpath(a, RAIZ) for a in glob.glob(os.path.join(RAIZ, '**', 'movimientos_*.csv'), recursive=True) if 'node_modules' not in a]
    if sueltos:
        falla('hay un archivo de movimientos en el repositorio: ' + ', '.join(sueltos))
    guion = open(GUION, encoding='utf-8').read() + open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'acceso-paginas.js'), encoding='utf-8').read().split('Ronda 104')[1].split('function agoraHoja')[0]
    if re.search(r'localStorage|sessionStorage\.setItem|indexedDB', guion):
        falla('la Tesorería no guarda nada en el navegador')
    panel = os.path.join(RAIZ, acceso.PANEL)
    if os.path.exists(panel):
        h = open(panel, encoding='utf-8').read()
        if 'id="ac-hoja-tesoreria"' not in h or 'tesoreria.js' not in h or 'data-hoja="tesoreria"' not in h:
            falla('el panel no trae la hoja «Tesorería» o su guion')
        hoja = h[h.index('id="ac-hoja-tesoreria"'):].split('</section>\n    <section class="ac-hoja"')[0]
        if re.search(r'\$\s?\d', hoja):
            falla('la hoja «Tesorería» no lleva montos escritos en la página')
        for otra in glob.glob(os.path.join(RAIZ, '*.html')):
            if otra != panel and 'tesoreria_movimientos' in open(otra, encoding='utf-8', errors='ignore').read():
                falla('%s nombra la tabla de la Tesorería: solo el panel la usa' % os.path.basename(otra))
    print('prueba_tesoreria: %d columnas iguales en la tabla y en el panel, una sola política con es_admin(), '
          '%d movimientos de prueba con la misma cuenta en Python y en el navegador, y el CSV va y vuelve entero' % (len(cols), len(movs)))


if __name__ == '__main__':
    main()
