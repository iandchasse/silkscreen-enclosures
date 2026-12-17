"""Offscreen VTK renderer for STL parts (after enclosures/case-426/src/render.py).

render([(stl, '#rrggbb', opacity), ...], 'out.png', view='iso_front', clip=['x:10', 'y:5:flip'], focus=(x0,x1,y0,y1,z0,z1))
Views look from the named direction at the parts' centre; the board frame: +Z the screen, +Y the board's top end.
"""
import sys
from pathlib import Path
import vtk

VIEWS = {
    'front': ((0, 0, 1), (0, 1, 0)),
    'back': ((0, 0, -1), (0, 1, 0)),
    'right': ((1, 0, 0), (0, 0, 1)),
    'left': ((-1, 0, 0), (0, 0, 1)),
    'top': ((0, 1, 0), (0, 0, 1)),
    'bottom': ((0, -1, 0), (0, 0, 1)),
    'iso_front': ((0.55, -0.75, 0.9), (0, 0, 1)),
    'iso_front_l': ((-0.55, -0.75, 0.9), (0, 0, 1)),
    'iso_back': ((-0.55, -0.75, -0.9), (0, 0, -1)),
    'iso_back_r': ((0.45, -0.55, -1.0), (0, 1, 0)),
    'iso_back_l': ((-0.45, -0.55, -1.0), (0, 1, 0)),
    'iso_inside': ((0.35, -0.6, -1.0), (0, 1, 0)),
    'portrait_front': ((0, 0, 1), (1, 0, 0)),          # held like a Kindle Oasis: chin (grip) on the right, +X up
    'portrait_back': ((0, 0, -1), (1, 0, 0)),
    'portrait_iso': ((-0.45, -0.35, 0.85), (1, 0, 0)),
    'portrait_iso_back': ((-0.45, -0.35, -0.85), (1, 0, 0)),
    'edge_top_iso': ((0.9, -0.35, 0.45), (0, 0, 1)),
    'section_x': ((1, 0, 0), (0, 0, 1)),
    'section_xm': ((-1, 0, 0), (0, 0, 1)),
    'section_y': ((0, -1, 0), (0, 0, 1)),
    'section_ym': ((0, 1, 0), (0, 0, 1)),
    'flank_keys': ((0.85, -0.3, -0.55), (0, 0, -1)),     # v3: the spine's +X flank from behind
    'grip_iso': ((-0.35, -0.8, -0.75), (0, 0, -1)),
    'stand_back': ((0.55, 0.85, 0.45), (0, 0, 1)),        # kick_concept's world: standing on the grip edge, back +Y
    'stand_front': ((0.45, -0.85, 0.35), (0, 0, 1)),
    'land_iso': ((0.45, -0.35, 0.85), (0, 1, 0)),          # v5 round 3: the chin (keys) down, as the slide cover stands
    'land_iso_back': ((-0.45, -0.35, -0.85), (0, 1, 0)),
    'land_iso_side': ((0.8, -0.35, 0.65), (0, 1, 0)),
}


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def render(parts, out, view='iso_front', clip=(), focus=None, size=(1400, 1000), ortho=False, bg='#f4f1ea', zoom=None,
           edges=False):
    ren = vtk.vtkRenderer()
    ren.SetBackground(*hex_rgb(bg))
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetSize(*size)
    win.AddRenderer(ren)
    win.SetMultiSamples(8)
    planes = []
    for c in clip:
        bits = c.split(':')
        axis, val = bits[0], float(bits[1])
        flip = len(bits) > 2 and bits[2] == 'flip'
        n = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]
        if flip:
            n = tuple(-v for v in n)
        p = vtk.vtkPlane()
        p.SetOrigin(*(val if n[i] else 0 for i in range(3)))
        p.SetNormal(*n)
        planes.append(p)
    any_alpha = False
    for spec in parts:
        path, color, opacity, offset = (list(spec) + [None, 1.0, None])[:4]
        color = hex_rgb(color) if color else (0.75, 0.75, 0.72)
        if not Path(path).exists():
            print('missing', path, file=sys.stderr)
            continue
        r = vtk.vtkSTLReader()
        r.SetFileName(str(path))
        src = r
        if offset:
            tf = vtk.vtkTransform()
            tf.Translate(*offset)
            tpf = vtk.vtkTransformPolyDataFilter()
            tpf.SetTransform(tf)
            tpf.SetInputConnection(src.GetOutputPort())
            src = tpf
        for p in planes:
            cl = vtk.vtkClipPolyData()
            cl.SetInputConnection(src.GetOutputPort())
            cl.SetClipFunction(p)
            src = cl
        nrm = vtk.vtkPolyDataNormals()
        nrm.SetInputConnection(src.GetOutputPort())
        nrm.SetFeatureAngle(35)
        nrm.SplittingOn()
        m = vtk.vtkPolyDataMapper()
        m.SetInputConnection(nrm.GetOutputPort())
        act = vtk.vtkActor()
        act.SetMapper(m)
        pr = act.GetProperty()
        pr.SetColor(*color)
        pr.SetOpacity(opacity)
        any_alpha |= opacity < 1.0
        pr.SetAmbient(0.25)
        pr.SetDiffuse(0.75)
        pr.SetSpecular(0.15)
        pr.SetSpecularPower(20)
        if edges:
            pr.EdgeVisibilityOn()
            pr.SetEdgeColor(0.2, 0.2, 0.2)
        bp = vtk.vtkProperty()
        bp.SetColor(*(min(1, c * 0.55 + 0.1) for c in color))
        bp.SetAmbient(0.5)
        act.SetBackfaceProperty(bp)
        ren.AddActor(act)
    if any_alpha:
        win.SetAlphaBitPlanes(1)
        win.SetMultiSamples(0)
        ren.SetUseDepthPeeling(1)
        ren.SetMaximumNumberOfPeels(60)
        ren.SetOcclusionRatio(0.02)
    cam = ren.GetActiveCamera()
    d, up = VIEWS[view]
    b = list(focus) if focus else list(ren.ComputeVisiblePropBounds())
    cx, cy, cz = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2
    cam.SetFocalPoint(cx, cy, cz)
    cam.SetPosition(cx + d[0] * 400, cy + d[1] * 400, cz + d[2] * 400)
    cam.SetViewUp(*up)
    if ortho:
        cam.ParallelProjectionOn()
    ren.ResetCamera(*b)
    if ortho:
        # fit the bounds' projection on the screen's axes (ResetCamera fits their sphere, so a long thin edge came out
        # as wide as the window is tall)
        import numpy as np
        dop = np.array(cam.GetDirectionOfProjection())
        rt = np.cross(dop, np.array(up, float))
        rt /= np.linalg.norm(rt)
        vu = np.cross(rt, dop)
        vu /= np.linalg.norm(vu)
        cn = np.array([[x, y, z] for x in b[0:2] for y in b[2:4] for z in b[4:6]])
        cn -= cn.mean(axis=0)
        cam.SetParallelScale(max(np.abs(cn @ vu).max(), np.abs(cn @ rt).max() * size[1] / size[0]) * 1.06)
        if zoom:
            cam.Zoom(zoom)
    else:
        cam.Zoom(zoom if zoom else 1.3)
    ren.ResetCameraClippingRange()
    ren.RemoveAllLights()
    kit = vtk.vtkLightKit()
    kit.SetKeyLightIntensity(0.95)
    kit.AddLightsToRenderer(ren)
    win.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.SetInputBufferTypeToRGB()
    w2i.ReadFrontBufferOff()
    w2i.Update()
    wr = vtk.vtkPNGWriter()
    wr.SetFileName(str(out))
    wr.SetInputConnection(w2i.GetOutputPort())
    wr.Write()
    return out
