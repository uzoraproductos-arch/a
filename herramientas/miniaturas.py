"""Las miniaturas del Centro de Investigaciones (Ronda 61, 03-12-2026).

Cada Auditoría en imágenes tiene su ilustración a tamaño completo (cerca de
1 MB). El Centro de Investigaciones enseña 23 tarjetas dos veces, así que usa
una copia ligera de cada una: `assets/auditor/img/mini/<id>.webp`, de 480 px de
ancho. **La imagen original no se toca**: la copia se saca de ella y se anota la
huella SHA-256 del original en `mini/huellas.json`. `expedientes_inv.py` revisa
esa huella al generar: si la ilustración de una investigación cambia (o entra
una investigación nueva), la generación se detiene hasta volver a correr

    python3 herramientas/miniaturas.py

Se corre a mano (necesita Pillow); la generación diaria solo lee lo que dejó.
"""
import hashlib
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA = 'assets/auditor/img/mini'
HUELLAS = CARPETA + '/huellas.json'
ANCHO = 480


def archivo(id_):
    return '%s/%s.webp' % (CARPETA, id_)


def huella(ruta):
    return hashlib.sha256(open(os.path.join(RAIZ, ruta), 'rb').read()).hexdigest()


def revisa(pares):
    """pares: [(id, imagen original)]. Devuelve {id: miniatura} o detiene la generación si una copia falta o ya no
    corresponde a su original."""
    try:
        h = json.load(open(os.path.join(RAIZ, HUELLAS), encoding='utf-8'))
    except (OSError, ValueError):
        h = {}
    out = {}
    for id_, img in pares:
        if not os.path.exists(os.path.join(RAIZ, archivo(id_))) or h.get(id_) != huella(img):
            raise SystemExit('miniaturas.py: la miniatura de «%s» falta o su ilustración cambió: corre python3 herramientas/miniaturas.py' % id_)
        out[id_] = archivo(id_)
    return out


def generar():
    from PIL import Image
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import auditorias
    os.makedirs(os.path.join(RAIZ, CARPETA), exist_ok=True)
    h = {}
    for a in auditorias.AUDITORIAS:
        im = Image.open(os.path.join(RAIZ, a[1])).convert('RGB')
        im = im.resize((ANCHO, round(im.height * ANCHO / im.width)), Image.LANCZOS)
        im.save(os.path.join(RAIZ, archivo(a[0])), 'WEBP', quality=72, method=6)
        h[a[0]] = huella(a[1])
    json.dump(h, open(os.path.join(RAIZ, HUELLAS), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('miniaturas.py: %d miniaturas en %s' % (len(h), CARPETA))


if __name__ == '__main__':
    generar()
