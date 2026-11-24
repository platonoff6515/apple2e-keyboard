#!/usr/bin/env python3
"""Генерация упрощённых 3D-моделей «переключатель MX + колпачок» в формате STEP (AP214).

Начало модели: центр переключателя, z=0 — верх платы, размеры в мм. Колпачок условный
(усечённая пирамида), НЕ профиль оригинального IIe. Файлы пишутся вручную (без CAD-библиотек):
плоскогранные B-rep тела с цветом.
Запуск: python3 gen_models.py  ->  kicad/models/mx_<ширина>u.step
"""
import os

U = 19.05
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "kicad", "models")
WIDTHS = [1, 1.5, 1.75, 2.25, 5.5]

# Высоты (мм от верха платы): верх пластины 5,0; корпус до 11,6; колпачок 11,8…21,3
Z_PLATE_TOP = 5.0
Z_HOUSING_TOP = 11.6
Z_CAP0, Z_CAP1 = 11.8, 21.3


def frustum(a0, b0, z0, a1, b1, z1):
    """Усечённая пирамида: полуразмеры основания a0,b0 при z0 и верха a1,b1 при z1."""
    pts = [(-a0, -b0, z0), (a0, -b0, z0), (a0, b0, z0), (-a0, b0, z0),
           (-a1, -b1, z1), (a1, -b1, z1), (a1, b1, z1), (-a1, b1, z1)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return pts, faces


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(v):
    n = (v[0] ** 2 + v[1] ** 2 + v[2] ** 2) ** 0.5
    return (v[0] / n, v[1] / n, v[2] / n), n


class Step:
    def __init__(self):
        self.lines = []

    def add(self, text):
        self.lines.append(text)
        return len(self.lines)          # номер сущности (#n)

    def ref(self, n):
        return "#%d" % n


def write_step(path, name, solids):
    """solids: список (pts, faces, (r,g,b))."""
    st = Step()
    A = st.add
    app = A("APPLICATION_CONTEXT('automotive design')")
    A("APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#%d)" % app)
    pctx = A("PRODUCT_CONTEXT('',#%d,'mechanical')" % app)
    prod = A("PRODUCT('%s','%s','',(#%d))" % (name, name, pctx))
    A("PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(#%d))" % prod)
    pdf = A("PRODUCT_DEFINITION_FORMATION('','',#%d)" % prod)
    pdc = A("PRODUCT_DEFINITION_CONTEXT('part definition',#%d,'design')" % app)
    pd = A("PRODUCT_DEFINITION('design','',#%d,#%d)" % (pdf, pdc))
    pds = A("PRODUCT_DEFINITION_SHAPE('','',#%d)" % pd)
    # единицы и контекст
    lu = A("(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))")
    au = A("(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))")
    su = A("(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())")
    unc = A("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-05),#%d,'distance_accuracy_value','confusion accuracy')" % lu)
    ctx = A("(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#%d)) "
            "GLOBAL_UNIT_ASSIGNED_CONTEXT((#%d,#%d,#%d)) REPRESENTATION_CONTEXT('',''))" % (unc, lu, au, su))
    o = A("CARTESIAN_POINT('',(0.,0.,0.))")
    dz = A("DIRECTION('',(0.,0.,1.))")
    dx = A("DIRECTION('',(1.,0.,0.))")
    ax0 = A("AXIS2_PLACEMENT_3D('',#%d,#%d,#%d)" % (o, dz, dx))

    brep_ids, styled = [], []
    for pts, faces, rgb in solids:
        vp_pt = [A("CARTESIAN_POINT('',(%.6f,%.6f,%.6f))" % p) for p in pts]
        vtx = [A("VERTEX_POINT('',#%d)" % i) for i in vp_pt]
        cen = tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
        edges = {}                      # (min,max) -> номер EDGE_CURVE; направление min->max

        def edge(i, j):
            key = (min(i, j), max(i, j))
            if key not in edges:
                a, b = key
                d, ln = _norm(_sub(pts[b], pts[a]))
                dr = A("DIRECTION('',(%.8f,%.8f,%.8f))" % d)
                vc = A("VECTOR('',#%d,%.6f)" % (dr, ln))
                li = A("LINE('',#%d,#%d)" % (vp_pt[a], vc))
                edges[key] = A("EDGE_CURVE('',#%d,#%d,#%d,.T.)" % (vtx[a], vtx[b], li))
            return edges[key], (i < j)

        adv = []
        for f in faces:
            fp = [pts[i] for i in f]
            n, _ = _norm(_cross(_sub(fp[1], fp[0]), _sub(fp[2], fp[1])))
            fc = tuple(sum(p[k] for p in fp) / len(fp) for k in range(3))
            if sum(n[k] * (fc[k] - cen[k]) for k in range(3)) < 0:
                f = tuple(reversed(f))
                fp = [pts[i] for i in f]
                n, _ = _norm(_cross(_sub(fp[1], fp[0]), _sub(fp[2], fp[1])))
            oes = []
            for k in range(len(f)):
                i, j = f[k], f[(k + 1) % len(f)]
                e, fwd = edge(i, j)
                oes.append(A("ORIENTED_EDGE('',*,*,#%d,%s)" % (e, ".T." if fwd else ".F.")))
            loop = A("EDGE_LOOP('',(%s))" % ",".join("#%d" % x for x in oes))
            bound = A("FACE_OUTER_BOUND('',#%d,.T.)" % loop)
            ref, _ = _norm(_sub(fp[1], fp[0]))
            pp = A("CARTESIAN_POINT('',(%.6f,%.6f,%.6f))" % fp[0])
            pn = A("DIRECTION('',(%.8f,%.8f,%.8f))" % n)
            pr = A("DIRECTION('',(%.8f,%.8f,%.8f))" % ref)
            axp = A("AXIS2_PLACEMENT_3D('',#%d,#%d,#%d)" % (pp, pn, pr))
            pl = A("PLANE('',#%d)" % axp)
            adv.append(A("ADVANCED_FACE('',(#%d),#%d,.T.)" % (bound, pl)))
        shell = A("CLOSED_SHELL('',(%s))" % ",".join("#%d" % x for x in adv))
        sol = A("MANIFOLD_SOLID_BREP('%s',#%d)" % (name, shell))
        brep_ids.append(sol)
        col = A("COLOUR_RGB('',%.4f,%.4f,%.4f)" % rgb)
        fac = A("FILL_AREA_STYLE_COLOUR('',#%d)" % col)
        fas = A("FILL_AREA_STYLE('',(#%d))" % fac)
        sfa = A("SURFACE_STYLE_FILL_AREA(#%d)" % fas)
        ssd = A("SURFACE_SIDE_STYLE('',(#%d))" % sfa)
        ssu = A("SURFACE_STYLE_USAGE(.BOTH.,#%d)" % ssd)
        psa = A("PRESENTATION_STYLE_ASSIGNMENT((#%d))" % ssu)
        styled.append(A("STYLED_ITEM('color',(#%d),#%d)" % (psa, sol)))

    rep = A("ADVANCED_BREP_SHAPE_REPRESENTATION('',(%s),#%d)" % (
        ",".join("#%d" % x for x in brep_ids + [ax0]), ctx))
    A("SHAPE_DEFINITION_REPRESENTATION(#%d,#%d)" % (pds, rep))
    A("MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(%s),#%d)" % (
        ",".join("#%d" % x for x in styled), ctx))

    with open(path, "w") as fh:
        fh.write("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('%s'),'2;1');\n" % name)
        fh.write("FILE_NAME('%s','2026-11-23T00:00:00',(''),(''),'gen_models.py','','');\n" % os.path.basename(path))
        fh.write("FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n")
        for i, t in enumerate(st.lines, 1):
            fh.write("#%d=%s;\n" % (i, t))
        fh.write("ENDSEC;\nEND-ISO-10303-21;\n")


def model(w):
    solids = []
    p, f = frustum(7.0, 7.0, 0.0, 7.0, 7.0, Z_PLATE_TOP)                 # нижний корпус (сквозь пластину)
    solids.append((p, f, (0.12, 0.12, 0.12)))
    p, f = frustum(7.8, 7.8, Z_PLATE_TOP, 7.8, 7.8, Z_HOUSING_TOP)       # верхний корпус
    solids.append((p, f, (0.18, 0.18, 0.20)))
    a0, b0 = (w * U - 0.9) / 2.0, (U - 0.9) / 2.0                         # колпачок
    p, f = frustum(a0, b0, Z_CAP0, a0 - 2.6, b0 - 2.2, Z_CAP1)
    solids.append((p, f, (0.86, 0.83, 0.72)))
    return solids


def main():
    os.makedirs(OUT, exist_ok=True)
    for w in WIDTHS:
        nm = "mx_%su" % ("%g" % w)
        write_step(os.path.join(OUT, nm + ".step"), nm, model(w))
        print(nm + ".step")
    for f in os.listdir(OUT):                    # убрать старые wrl
        if f.endswith(".wrl"):
            os.remove(os.path.join(OUT, f))


if __name__ == "__main__":
    main()
