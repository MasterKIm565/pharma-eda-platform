---
name: "floorplan-3d-ppt"
description: "보관소·챔버 평면도(센서 설치 위치도)를 3D 아이소메트릭 도식 + 2D 평면도 PPT로 변환할 때 사용. 온도 맵핑 TDS/EMS 위치·높이, 랙·적재물·유닛쿨러·문 도식화."
---

# 평면도 → 3D 도식 PPT (Floor Plan to 3D CAD-style PPT)

RQP/RQR의 "센서 설치 위치도"(2D 평면도 + Location/Sensor 표)를 받아 **편집 가능한 PPT 네이티브 도형**으로
① 3D 아이소메트릭 도식, ② 동일 좌표의 2D 평면도를 만든다. 엔진(`fp3d.py`)은 이 문서 하단에 전문 포함 —
작업 디렉터리에 그대로 저장해 사용한다.

## 1. 입력 확인 (첨부자료 먼저)

필수:
- 평면도 이미지 (Location 번호, TDS 번호·글자색, 유닛쿨러, 문, 적재 구역 표기)
- Location–Sensor 표 (Location / Sensor / Location 설명 / Consideration)
- 보관소 면적·체적 (RQP 2.1 표) → **실 높이 = 체적 ÷ 면적**

있으면 반영:
- 선반·랙 규격(W×D×H, 단수, 단 높이), 주요 적재물·최대 적재량(6.1.x 문구), 유닛쿨러 형태(천장형 Swirl Diffuser / 벽걸이)
- 사용자가 제시한 기존 3D 캡처(스타일 기준)

체적이 없으면 높이 **3.00 m 가정 + 슬라이드·보고에 "Provisional" 명시** 후 확인 요청.

## 2. 평면도 판독 절차

1. 평면도 이미지를 PIL로 crop·확대(3–4배)해서 확인 — 작은 TDS 라벨·화살표 판독용.
2. 실내 외곽(점선/실선 박스)의 픽셀 bbox → `plan_px`. 실 W×D는 `면적`과 bbox 종횡비로 산출(엔진 자동).
3. 각 객체의 픽셀 좌표 기록: Location 박스 중심, 적재 구역, 랙, 유닛쿨러, 문(벽·구간), 칸막이(Ante).
4. 표와 도면을 교차 대조 — **센서 번호/Location 불일치는 표 기준으로 작성하고 반드시 보고**.
5. 방향 규칙: 평면도 위쪽 = 후면 벽(v=0), 아래 = 전면(v=D), 좌→우 = u.

## 3. 높이 규칙 (사용자 확정 — 변경 금지)

| 구분 | 규칙 |
|---|---|
| 상단 Top (빨강) | 키 174 cm 남성이 손을 최대로 올려 설치하는 높이 = 1.24 × 신장 ≈ **215–216 cm**. 천장 아님. **반드시 모든 랙·적재품보다 높게** — 랙이 더 높으면 올라가서 설치하므로 `랙 최고높이 + 15 cm` |
| 중단 Middle (파랑) | 상단–하단 중간 (≈118 cm) |
| 하단 Bottom (검정) | 바닥 이격 20 cm |
| 바닥 Floor (검정) | 표에 "floor" 명시 시 0 cm |
| EMS (코랄) | 기본 중단. 사용자가 위치(예: 랙 3단)를 지정하면 그 높이. "Near the EMS" 센서는 EMS와 같은 높이·인접 배치 |
| 동일 Location 3센서 | 번호 순서 = 상/중/하 (TDS 01 상, 02 중, 03 하) |

엔진 `heights()`가 자동 계산하고, 상단이 최고 적재보다 낮으면 `WARN` 출력.

## 4. 도식 스타일 (사용자 승인 형태)

- 투영: yaw −22°, pitch 38° 정사영, 전면 상부 시점. 수직은 실척, 수평은 좁은 방이면 `hf` 1.5–2.0 확대
- 바닥 연회색 `EDEDED`, 후면 모서리 실선, 근경 벽·천장 모서리 점선, 벽면 채움 없음
- 글꼴 **Times New Roman** 전체, **텍스트 배경 없음**, **그림자·효과 전부 제거**(엔진 `strip_effects`)
- 센서 = 점(평면도 글자색 유지: 상 `FF0000` / 중 `0070C0` / 하·바닥 `000000` / EMS `E8574A`), 점+라벨 그룹(그룹명에 높이 기록 → PPT에서 드래그 조정)
- 라벨은 센서번호만(`show_height: true`면 높이 병기)
- Location: 바닥 파란 점선 사각형 + 번호, 다단 Location에는 회색 점선 높이 가이드
- 적재 구역: 연주황 바닥 패치 + 주황 점선. 랙: 주황 와이어프레임. 적재물(박스): **흐리게**(흰 채움 85 % 투명, 연주황 얇은 선)
- 유닛쿨러: 반투명. 천장형 = Swirl Diffuser 원판(천장), 벽걸이 = 반투명 박스 + 전방 하향 대각 화살표
- 좌측 높이 눈금자 `H = x.xx m (Room height)`, 우측 범례 + `Room height x.xx m = 체적 ÷ 면적`
- 2D 평면도 슬라이드: 동일 좌표·동일 범례, Location 옆에 센서번호 색상 목록, 문 스윙 호, 하단 실명

## 5. 작업 순서

1. 하단 `fp3d.py`를 작업 디렉터리에 저장 (`python-pptx`, `lxml` 필요)
2. §2 판독 결과로 `spec.json` 작성 (§6 스키마)
3. `python fp3d.py spec.json out.pptx` → 콘솔의 실 치수·높이·`WARN` 확인
4. 렌더 QA: `soffice --convert-to pdf` → `pdftoppm -r 80` → 이미지 확인
   - 라벨–도형/라벨–라벨 겹침 → `side`/`plan_side`/`plan_dxy`/`labels3d.dx,dy`로 조정
   - 객체 간 겹침(카트–박스 등) → 좌표 조정
   - 상단 센서가 랙·적재물 위인지, 유닛쿨러가 천장인지
5. 산출물 전달 + 보고: 실 높이 근거, 높이 기준, 가정값(체적·적재물 수량·카트 규격 등), 도면–표 불일치

여러 보관소는 spec을 보관소별로 만들고 `Doc` 여러 개 대신 spec 리스트를 순회해 한 PPT에 슬라이드를 추가해도 됨(`Doc.prs`를 공유하도록 수정).

## 6. spec.json 스키마

좌표는 `"px": [...]`(평면도 픽셀, `plan_px` 기준 자동 환산) 또는 `"m": [...]`(미터) 중 택1.
사각형 = `[x0, y0, x1, y1]`, 점 = `[x, y]`. 높이 키 `"T"|"M"|"B"|"F"` 또는 숫자(m).

```json
{
  "title": "Cold Storage 3, 1402",
  "room": {"area": 8.66, "volume": 25.98},          // 또는 "W","D","height"
  "plan_px": [100, 8, 415, 282],                      // 평면도 실내 bbox (px)
  "hf": 1.5,                                          // 수평 확대 (좁은 방)
  "heights": {"stature_cm": 174},                     // 선택: top/middle/bottom/max_load_m 강제
  "show_height": false,
  "plan_slide": true,
  "legend_load": "UF/DF Membrane container",          // 선택: 적재물 범례
  "zones":  [{"px": [102, 28, 413, 95], "label": "Material Loading Location"}],
  "racks":  [{"m": [2.16, 2.09, 3.11, 2.69], "height": 1.98, "tiers": [0.30, 0.72, 1.14, 1.56, 1.98],
              "contents": {"w": 0.29, "d": 0.19, "h": 0.30, "nx": 2, "ny": 2}}],
  "loads":  [{"name": "UF/DF Membrane container", "size": [0.29, 0.19, 0.30], "stack": 1,
              "at": [[0.47, 0.31], [0.78, 0.31]]}],    // 박스 좌상단 (m), "unit":"px" 가능
  "carts":  [{"m": [1.55, 0.31], "w": 0.70, "d": 0.50, "height": 0.95}],
  "coolers":[{"type": "swirl", "px": [196, 130], "r": 0.30, "label": "Unit Cooler 2 (Swirl Diffuser)"},
             {"type": "wall", "px": [210, 18, 503, 100], "dir": [0, 1], "label": "Unit Cooler 1"}],
  "doors":  [{"wall": "left", "span": [1.62, 2.69], "height": 2.1, "swing": "out"}],   // left|right|rear|front, span=m
  "partitions": [{"u": 7.2}],                          // Ante 칸막이 (선택)
  "locations": [
    {"n": 1, "px": [118, 50], "side": "R", "plan_side": "B",
     "sensors": [["TDS 01", "T"], ["TDS 02", "M", [0, 0], "L"], ["TDS 03", "B"]]},
    {"n": 6, "m": [2.32, 2.26], "plan_side": "L", "plan_dxy": [-0.1, -0.12],
     "sensors": [["TDS 14", 1.26], ["EMS", 1.26, [-0.13, 0.13], "L"]]}
  ],                                                   // sensor = [이름, 높이, [du,dv] 오프셋, 라벨 방향 L|R]
  "labels3d": [{"m": [0.45, 0.90], "z": 0, "text": "Material Loading Location", "color": "C55A11", "align": "C", "dx": 0, "dy": 0.08}],
  "labels2d": [{"px": [190, 88], "text": "Material Loading Location"}]
}
```
(JSON에는 주석 불가 — 실제 파일에서는 `//` 주석 제거)

`plan_side`: 2D 평면도에서 센서 목록 위치 `R|L|B|U`, `plan_dxy`: 인치 단위 미세 이동.

## 7. 주의

- 편집은 python-pptx 스크립트로 재생성 — 생성 후 수작업 XML 수정 금지
- 객체가 실 밖이면 엔진이 `WARN` 출력 → 좌표 수정
- 적재물 규격·수량·카트 규격이 문서에 없으면 가정값으로 그리고 보고
- 영문·단위는 Times New Roman, 보관소 명칭은 "Cold Storage" 등 문서 표기 통일

## 8. 엔진 전문 (`fp3d.py`)

```python
"""fp3d.py — Floor plan -> 3D isometric + 2D plan PPT engine (python-pptx).
Usage: python fp3d.py spec.json out.pptx      (spec format: see SKILL.md)"""
import json, math, sys
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

FONT = 'Times New Roman'
COL = {'T': 'FF0000', 'M': '0070C0', 'B': '000000', 'F': '000000', 'E': 'E8574A'}
LOAD, LOADL, BLUE_L = 'F4B183', 'C55A11', '2E75B6'
YAW, PITCH = math.radians(-22), math.radians(38)
cy, sy, cp, sp = math.cos(YAW), math.sin(YAW), math.cos(PITCH), math.sin(PITCH)
def rgb(h): return RGBColor.from_string(h)
def raw(u, v, z): return u * cy + v * sy, (-u * sy + v * cy) * sp - z * cp
def facing(n): return (-n[0] * sy + n[1] * cy) * cp + n[2] * sp > 0


def heights(spec):
    """Height rule: Top = max vertical reach of installer (≈1.24×stature), but always above
    the highest rack/load (+0.15 m, installer climbs). Bottom 0.20 m. Middle = midpoint."""
    h = spec.get('heights', {})
    reach = round(h.get('stature_cm', 174) * 1.24) / 100
    hi = max([r.get('height', 0) for r in spec.get('racks', [])] +
             [l.get('size', [0, 0, 0])[2] * l.get('stack', 1) for l in spec.get('loads', [])] +
             [c.get('height', 0) for c in spec.get('carts', [])] + [h.get('max_load_m', 0)])
    T = h.get('top', max(reach, round(hi + 0.15, 2)))
    B = h.get('bottom', 0.20)
    return {'T': T, 'M': h.get('middle', round((T + B) / 2, 2)), 'B': B, 'F': 0.0, 'reach': reach, 'max_load': hi}


class Doc:
    def __init__(self, spec):
        self.s = spec
        r = spec['room']
        self.H = r.get('height') or round(r['volume'] / r['area'], 2)
        if 'W' in r: self.W, self.D = r['W'], r['D']
        else:   # from plan pixel aspect + documented area
            x0, y0, x1, y1 = spec['plan_px']; a = (x1 - x0) / (y1 - y0)
            self.W, self.D = math.sqrt(r['area'] * a), math.sqrt(r['area'] / a)
        self.hz = heights(spec)
        self.prs = Presentation(); self.prs.slide_width, self.prs.slide_height = Inches(13.333), Inches(7.5)

    # plan px or metres -> metres
    def m(self, p):
        if isinstance(p, dict): p = p.get('m') or self.px(p['px'])
        return p
    def px(self, p):
        x0, y0, x1, y1 = self.s['plan_px']
        out = []
        for i, c in enumerate(p):
            out.append((c - x0) * self.W / (x1 - x0) if i % 2 == 0 else (c - y0) * self.D / (y1 - y0))
        return out
    def z(self, k): return self.hz[k] if isinstance(k, str) else k

    # ---------------- primitives ----------------
    def _alpha(self, sh, a):
        clr = sh.fill._xPr.find(qn('a:solidFill'))[0]; e = etree.SubElement(clr, qn('a:alpha')); e.set('val', str(int(a * 1000)))
    def _style(self, sh, fill, line, lw, alpha, dash):
        if fill: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill); alpha is not None and self._alpha(sh, alpha)
        else: sh.fill.background()
        if line:
            sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
            if dash: sh.line.dash_style = dash
        else: sh.line.fill.background()
    def poly2(self, pts, fill=None, line='7F7F7F', lw=0.75, alpha=None, dash=None, close=True, name=None, tgt=None):
        tgt = tgt or self.sh
        fb = tgt.build_freeform(Inches(pts[0][0]), Inches(pts[0][1]), scale=1.0)
        fb.add_line_segments([(Inches(x), Inches(y)) for x, y in pts[1:]], close=close)
        s = fb.convert_to_shape(); self._style(s, fill, line, lw, alpha, dash)
        if name: s.name = name
        return s
    def line(self, x1, y1, x2, y2, color='404040', lw=1.0, dash=None, name=None):
        c = self.sh.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c.line.color.rgb = rgb(color); c.line.width = Pt(lw)
        if dash: c.line.dash_style = dash
        if name: c.name = name
        return c
    def shape(self, kind, x, y, w, h, fill=None, line=None, lw=0.75, alpha=None, dash=None, name=None, tgt=None):
        s = (tgt or self.sh).add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        self._style(s, fill, line, lw, alpha, dash)
        if name: s.name = name
        return s
    def text(self, x, y, w, h, t, size=10.5, color='000000', align=PP_ALIGN.LEFT, tgt=None, name=None):
        tb = (tgt or self.sh).add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tb.fill.background()
        tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(0.03); tf.margin_top = tf.margin_bottom = 0
        for i, ln in enumerate(t if isinstance(t, list) else [t]):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = align
            segs = ln if isinstance(ln, list) else [(ln, {})]
            for st, o in segs:
                r = p.add_run(); r.text = st; r.font.name = FONT
                r.font.size = Pt(o.get('size', size)); r.font.color.rgb = rgb(o.get('color', color)); r.font.bold = o.get('bold', False)
        if name: tb.name = name
        return tb
    def ctext(self, x, y, t, size=9, color='404040', w=2.4, h=0.24, align=PP_ALIGN.CENTER):
        dx = {PP_ALIGN.CENTER: w / 2, PP_ALIGN.LEFT: 0, PP_ALIGN.RIGHT: w}[align]
        return self.text(x - dx, y - h / 2, w, h, t, size, color, align)

    # ---------------- 3D ----------------
    def P(self, u, v, z):
        a, b = raw(u * self.hf, v * self.hf, z); return self.ox + a * self.k, self.oy + b * self.k
    def poly(self, pts3, *a, **kw): return self.poly2([self.P(*p) for p in pts3], *a, **kw)
    def seg(self, a, b, color='7F7F7F', lw=0.75, dash=None, name=None):
        (x1, y1), (x2, y2) = self.P(*a), self.P(*b); return self.line(x1, y1, x2, y2, color, lw, dash, name)
    def quad(self, u0, v0, u1, v1, z, *a, **kw):
        return self.poly([(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)], *a, **kw)
    def box(self, u0, u1, v0, v1, z0, z1, fill='FFFFFF', line=LOAD, alpha=15, lw=0.5, name='Box'):
        F = [((0, -1, 0), [(u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1)]),
             ((0, 1, 0), [(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)]),
             ((1, 0, 0), [(u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)]),
             ((-1, 0, 0), [(u0, v0, z0), (u0, v1, z0), (u0, v1, z1), (u0, v0, z1)]),
             ((0, 0, 1), [(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)])]
        for n, pts in F:
            if facing(n): self.poly(pts, fill, line, lw, alpha=alpha, name=name)

    def slide3d(self):
        s = self.s; W, D, H = self.W, self.D, self.H
        self.hf = s.get('hf', 1.0)
        self.sh = self.prs.slides.add_slide(self.prs.slide_layouts[6]).shapes
        c = [raw(u * self.hf, v * self.hf, z) for u in (0, W) for v in (0, D) for z in (0, H)]
        x0, x1 = min(p[0] for p in c), max(p[0] for p in c); y0, y1 = min(p[1] for p in c), max(p[1] for p in c)
        BX0, BX1, BY0, BY1 = 0.9, 9.4, 0.35, 7.15
        self.k = min((BX1 - BX0) / (x1 - x0), (BY1 - BY0) / (y1 - y0))
        self.ox = BX0 + ((BX1 - BX0) - (x1 - x0) * self.k) / 2 - x0 * self.k
        self.oy = BY0 + ((BY1 - BY0) - (y1 - y0) * self.k) / 2 - y0 * self.k
        # shell
        self.quad(0, 0, W, D, 0, 'EDEDED', '595959', 1.25, name='Floor')
        for a, b in [((0, 0, 0), (0, 0, H)), ((0, 0, H), (W, 0, H))]: self.seg(a, b, '595959', 1.25, name='Wall edge')
        for a, b in [((0, 0, H), (0, D, H)), ((W, 0, 0), (W, 0, H)), ((W, 0, H), (W, D, H)), ((0, D, 0), (0, D, H)),
                     ((W, D, 0), (W, D, H)), ((0, D, H), (W, D, H))]:
            self.seg(a, b, '595959', 1.0, MSO_LINE.DASH, name='Wall / ceiling edge')
        for p in s.get('partitions', []):     # e.g. ante wall {"u":x} or {"v":y}
            if 'u' in p: u = self.m(p)[0] if 'px' in p else p['u']; self.poly([(u, 0, 0), (u, D, 0), (u, D, H), (u, 0, H)], 'D9D9D9', '7F7F7F', 1.0, alpha=40, name='Partition')
        for zn in s.get('zones', []):
            u0, v0, u1, v1 = self.m(zn); self.quad(u0, v0, u1, v1, 0.003, 'F8CBAD', LOADL, 1.0, alpha=45, dash=MSO_LINE.DASH, name=zn.get('label', 'Zone'))
        for r in s.get('racks', []): self.rack3d(r)
        for l in s.get('loads', []): self.load3d(l)
        for c_ in s.get('carts', []): self.cart3d(c_)
        for c_ in s.get('coolers', []): self.cooler3d(c_)
        for d in s.get('doors', []): self.door3d(d)
        self.locations3d(); self.sensors3d(); self.labels3d(); self.ruler(); self.legend()

    def rack3d(self, r):
        u0, v0, u1, v1 = self.m(r); tiers = r['tiers']
        for z in tiers: self.quad(u0, v0, u1, v1, z, 'FBE5D6', LOAD, 0.75, alpha=25, name='Rack shelf')
        for pu, pv in [(u0, v0), (u1, v0), (u0, v1), (u1, v1)]: self.seg((pu, pv, 0), (pu, pv, tiers[-1]), LOAD, 1.25, name='Rack post')
        c = r.get('contents')
        if c:
            for z in tiers[:-1]:
                for i in range(c['nx']):
                    for j in range(c['ny']):
                        a = u0 + (u1 - u0) * (i + 0.5) / c['nx'] - c['w'] / 2; b = v0 + (v1 - v0) * (j + 0.5) / c['ny'] - c['d'] / 2
                        self.box(a, a + c['w'], b, b + c['d'], z + 0.01, z + 0.01 + c['h'], 'FFFFFF', LOAD, 10, 0.5, 'Rack content')
    def load3d(self, l):
        w, d, h = l['size']; items = []
        for p in l['at']:
            u, v = self.m({'px': p} if l.get('unit') == 'px' else {'m': p}); items.append((u, v))
        for u, v in sorted(items, key=lambda t: raw(t[0], t[1], 0)[1]):
            for k in range(l.get('stack', 1)): self.box(u, u + w, v, v + d, k * h, (k + 1) * h, name=l.get('name', 'Load'))
    def cart3d(self, c):
        u0, v0 = self.m(c)[:2]; u1, v1 = u0 + c['w'], v0 + c['d']; h = c.get('height', 0.95)
        for z in (0.25, h - 0.05): self.quad(u0, v0, u1, v1, z, 'F2F2F2', '7F7F7F', 0.75, alpha=40, name='Cart shelf')
        for pu, pv in [(u0, v0), (u1, v0), (u0, v1), (u1, v1)]:
            self.seg((pu, pv, 0.1), (pu, pv, h - 0.05), '7F7F7F', 1.25, name='Cart post')
            x, y = self.P(pu, pv, 0.05); self.shape(MSO_SHAPE.OVAL, x - 0.045, y - 0.045, 0.09, 0.09, '595959', name='Caster')
        hu = u0 - 0.12
        for a, b in [((u0, v0 + 0.1, h - 0.05), (hu, v0 + 0.1, h + 0.05)), ((u0, v1 - 0.1, h - 0.05), (hu, v1 - 0.1, h + 0.05)),
                     ((hu, v0 + 0.1, h + 0.05), (hu, v1 - 0.1, h + 0.05))]: self.seg(a, b, '7F7F7F', 1.25, name='Cart handle')
    def swirl(self, cx, cy_, r, z, tgt3d=True, name='Swirl'):
        N = 48; ring = [(cx + r * math.cos(2 * math.pi * i / N), cy_ + r * math.sin(2 * math.pi * i / N)) for i in range(N)]
        f = (lambda u, v: self.P(u, v, z)) if tgt3d else self.q
        self.poly2([f(*p) for p in ring], 'DDEBF7', BLUE_L, 0.75, name=name)
        for k in range(10):
            a0 = 2 * math.pi * k / 10
            pts = [f(cx + r * (0.18 + 0.78 * t / 8) * math.cos(a0 + 1.1 * t / 8), cy_ + r * (0.18 + 0.78 * t / 8) * math.sin(a0 + 1.1 * t / 8)) for t in range(9)]
            self.poly2(pts, None, BLUE_L, 0.6, close=False, name=name + ' vane')
    def cooler3d(self, c):
        if c['type'] == 'swirl':
            u, v = self.m(c)[:2]; self.swirl(u, v, c.get('r', 0.30), self.H - 0.05, name=c.get('label', 'Unit Cooler'))
        else:   # wall-hung box, translucent, diagonal discharge along dir
            u0, v0, u1, v1 = self.m(c); z0, z1 = self.H - 0.65, self.H - 0.2
            self.box(u0, u1, v0, v1, z0, z1, 'FFFFFF', BLUE_L, 45, 0.75, c.get('label', 'Unit Cooler'))
            du, dv = c.get('dir', [0, 1]); n = 3
            for i in range(n):
                f = (i + 0.5) / n
                pu = u0 + (u1 - u0) * (f if dv else (1 if du > 0 else 0)); pv = v0 + (v1 - v0) * (f if du else (1 if dv > 0 else 0))
                self.arrow3((pu, pv, (z0 + z1) / 2), (du * 0.78, dv * 0.78, -0.62), (-dv, du, 0))
    def arrow3(self, p0, d, w, L=0.8, sw=0.05, hw=0.12, hl=0.2):
        pts = [(-sw, 0), (-sw, L - hl), (-hw, L - hl), (0, L), (hw, L - hl), (sw, L - hl), (sw, 0)]
        self.poly([tuple(p0[i] + d[i] * a + w[i] * b for i in range(3)) for b, a in pts], '9DC3E6', BLUE_L, 0.5, alpha=60, name='Air flow')
    def door3d(self, d):
        a, b = d['span']; h = d.get('height', 2.1); W, D = self.W, self.D
        P = {'left': lambda t, z: (0, t, z), 'right': lambda t, z: (W, t, z), 'rear': lambda t, z: (t, 0, z), 'front': lambda t, z: (t, D, z)}[d['wall']]
        self.poly([P(a, 0), P(a, h), P(b, h), P(b, 0)], None, '404040', 1.5, close=False, name='Door')
        x, y = self.P(*P(a + (b - a) * 0.25, h + 0.12)); self.ctext(x, y, 'Door', 9, w=0.6)
    def locations3d(self):
        for L in self.s['locations']:
            u, v = self.m(L)[:2]; r = 0.12
            self.quad(u - r, v - r, u + r, v + r, 0.006, None, BLUE_L, 1.25, dash=MSO_LINE.DASH, name=f"Location {L['n']}")
            x, y = self.P(u - r - 0.1, v, 0); self.ctext(x - 0.15, y, str(L['n']), 12, BLUE_L, 0.3, align=PP_ALIGN.RIGHT)
            zs = [self.z(sn[1]) for sn in L['sensors']]
            if max(zs) > 0.3: self.seg((u, v, 0), (u, v, max(zs) + 0.12), 'A6A6A6', 0.75, MSO_LINE.DASH, name='Height guide')
    def sensors3d(self):
        items = []
        for L in self.s['locations']:
            u, v = self.m(L)[:2]
            for sn in L['sensors']:
                off = sn[2] if len(sn) > 2 else [0, 0]
                items.append((sn[0], u + off[0], v + off[1], self.z(sn[1]), COL['E' if sn[0].startswith('EMS') else (sn[1] if isinstance(sn[1], str) else 'M')],
                              (sn[3] if len(sn) > 3 else L.get('side', 'R'))))
        show_h = self.s.get('show_height', False); DOT = 0.17
        for nm, u, v, z, col, side in sorted(items, key=lambda t: raw(t[1], t[2], 0)[1]):
            x, y = self.P(u, v, z); g = self.sh.add_group_shape()
            self.shape(MSO_SHAPE.OVAL, x - DOT / 2, y - DOT / 2, DOT, DOT, col, 'FFFFFF', 1.25, tgt=g.shapes)
            hz = 'Floor' if z < 0.01 else '%d cm' % round(z * 100)
            t = [[(nm, {})] + ([('  ' + hz, {'size': 8})] if show_h else [])]
            w = 1.3 if show_h else 0.8
            if side == 'R': self.text(x + DOT / 2 + 0.03, y - 0.12, w, 0.24, t, 10.5, col, tgt=g.shapes)
            else: self.text(x - DOT / 2 - 0.03 - w, y - 0.12, w, 0.24, t, 10.5, col, PP_ALIGN.RIGHT, tgt=g.shapes)
            g.name = f'{nm} ({hz})'
    def labels3d(self):
        for lb in self.s.get('labels3d', []):   # {"m":[u,v], "z":h, "text":..., "color":hex, "align":"C|L|R", "dx":in, "dy":in}
            x, y = self.P(*self.m(lb)[:2], lb.get('z', 0)); al = {'C': PP_ALIGN.CENTER, 'L': PP_ALIGN.LEFT, 'R': PP_ALIGN.RIGHT}[lb.get('align', 'C')]
            self.ctext(x + lb.get('dx', 0), y + lb.get('dy', 0), lb['text'], lb.get('size', 9), lb.get('color', '404040'), lb.get('w', 2.6), lb.get('h', 0.24), al)
    def ruler(self):
        rx = 1.0; yb = self.P(0, self.D, 0)[1]; yt = self.P(0, self.D, self.H)[1]
        for yy in (yt, yb): self.line(rx - 0.12, yy - 0.03, rx + 0.12, yy + 0.03, '404040', 1.25)
        self.line(rx, yt, rx, yb, '404040', 1.25)
        self.text(rx - 0.95, (yt + yb) / 2 - 0.22, 1.5, 0.45, [[('H = %.2f m' % self.H, {'size': 13})], [('(Room height)', {'size': 9})]], 13, align=PP_ALIGN.CENTER)
    def legend(self, plan=False):
        LX, LY = 10.0, 2.55
        self.ctext(LX, LY, 'Legend', 13, '000000', 1.5, align=PP_ALIGN.LEFT)
        rows = [(COL['T'], 'TDS Top'), (COL['M'], 'TDS Middle'), (COL['B'], 'TDS Bottom / Floor'), (COL['E'], 'EMS')]
        for i, (c, t) in enumerate(rows):
            yy = LY + 0.42 + i * 0.4; self.shape(MSO_SHAPE.OVAL, LX + 0.03, yy - 0.085, 0.17, 0.17, c)
            self.ctext(LX + 0.35, yy, t, 11, '000000', 2.4, align=PP_ALIGN.LEFT)
        yy = LY + 0.42 + 4 * 0.4
        self.shape(MSO_SHAPE.RECTANGLE, LX, yy - 0.08, 0.24, 0.16, None, BLUE_L, 0.75, dash=MSO_LINE.DASH)
        self.ctext(LX + 0.35, yy, 'Location Number', 11, '000000', 2.4, align=PP_ALIGN.LEFT)
        r = self.s['room']
        t2 = ('%.2f m²' % r['area']) + (' / %.2f m³' % r['volume'] if 'volume' in r else '')
        info = [[('Area / Volume', {})], [(t2, {})]] if plan else [[('Room height', {})], [('%.2f m = %.2f m³ ÷ %.2f m²' % (self.H, r['volume'], r['area']) if 'volume' in r else '%.2f m' % self.H, {})]]
        self.text(LX, yy + 0.25, 3.2, 0.45, info, 10)
        if self.s.get('legend_load'):
            self.shape(MSO_SHAPE.RECTANGLE, LX, yy + 0.88, 0.24, 0.16, 'FFFFFF', LOAD, 0.75)
            self.ctext(LX + 0.35, yy + 0.96, self.s['legend_load'], 11, '000000', 2.8, align=PP_ALIGN.LEFT)

    # ---------------- 2D plan ----------------
    def q(self, u, v): return self.X0 + u * self.K, self.Y0 + v * self.K
    def rect(self, u0, v0, u1, v1, fill=None, line='595959', lw=1.0, dash=None, alpha=None, name=None):
        (x0, y0), (x1, y1) = self.q(u0, v0), self.q(u1, v1)
        return self.shape(MSO_SHAPE.RECTANGLE, x0, y0, x1 - x0, y1 - y0, fill, line, lw, alpha, dash, name)
    def slide_plan(self):
        s = self.s; W, D = self.W, self.D
        self.sh = self.prs.slides.add_slide(self.prs.slide_layouts[6]).shapes
        self.K = min(7.6 / W, 6.3 / D); self.X0 = 1.6; self.Y0 = (7.5 - D * self.K) / 2
        self.rect(0, 0, W, D, 'EDEDED', '404040', 2.0, name='Room')
        for p in s.get('partitions', []):
            if 'u' in p: u = self.m(p)[0] if 'px' in p else p['u']; x, y0 = self.q(u, 0); self.line(x, y0, x, self.q(u, D)[1], '404040', 1.5)
        for zn in s.get('zones', []):
            u0, v0, u1, v1 = self.m(zn); self.rect(u0, v0, u1, v1, 'F8CBAD', LOADL, 1.0, MSO_LINE.DASH, 45, zn.get('label'))
        for r in s.get('racks', []):
            u0, v0, u1, v1 = self.m(r); self.rect(u0, v0, u1, v1, 'FBE5D6', LOAD, 1.0, alpha=50, name='Rack')
            c = r.get('contents')
            if c:
                for i in range(c['nx']):
                    for j in range(c['ny']):
                        a = u0 + (u1 - u0) * (i + 0.5) / c['nx'] - c['w'] / 2; b = v0 + (v1 - v0) * (j + 0.5) / c['ny'] - c['d'] / 2
                        self.rect(a, b, a + c['w'], b + c['d'], 'FFFFFF', LOAD, 0.5, alpha=40)
        for l in s.get('loads', []):
            w, d, _ = l['size']
            for p in l['at']:
                u, v = self.m({'px': p} if l.get('unit') == 'px' else {'m': p}); self.rect(u, v, u + w, v + d, 'FFFFFF', LOAD, 0.5, alpha=40, name=l.get('name', 'Load'))
        for c in s.get('carts', []):
            u0, v0 = self.m(c)[:2]; u1, v1 = u0 + c['w'], v0 + c['d']
            self.rect(u0, v0, u1, v1, 'F2F2F2', '7F7F7F', 1.0, name='Cart'); self.rect(u0 - 0.12, v0 + 0.1, u0, v1 - 0.1, None, '7F7F7F', 1.0)
            for pu, pv in [(u0, v0), (u1, v0), (u0, v1), (u1, v1)]:
                x, y = self.q(pu, pv); self.shape(MSO_SHAPE.OVAL, x - 0.045, y - 0.045, 0.09, 0.09, '595959')
        for c in s.get('coolers', []):
            if c['type'] == 'swirl':
                u, v = self.m(c)[:2]; self.swirl(u, v, c.get('r', 0.30), 0, tgt3d=False, name=c.get('label', 'Unit Cooler'))
                x, y = self.q(u, v + c.get('r', 0.30)); self.ctext(x, y + 0.14, c.get('label', ''), 9)
            else:
                u0, v0, u1, v1 = self.m(c); self.rect(u0, v0, u1, v1, 'FFFFFF', BLUE_L, 1.0, name=c.get('label'))
                x, y = self.q((u0 + u1) / 2, v1); self.ctext(x, y + 0.14, c.get('label', ''), 9)
        for d in s.get('doors', []): self.door2d(d)
        for L in s['locations']:
            u, v = self.m(L)[:2]; r = 0.14
            self.rect(u - r, v - r, u + r, v + r, None, BLUE_L, 1.25, MSO_LINE.DASH, name=f"Location {L['n']}")
            x, y = self.q(u, v); self.ctext(x, y, str(L['n']), 12, BLUE_L, 0.3)
            rows = [[(sn[0], {'color': COL['E' if sn[0].startswith('EMS') else (sn[1] if isinstance(sn[1], str) else 'M')]})] for sn in L['sensors']]
            h = 0.2 * len(rows); side = L.get('plan_side', 'R'); R = r * self.K
            pos = {'R': (x + R + 0.06, y - h / 2, PP_ALIGN.LEFT), 'L': (x - R - 0.86, y - h / 2, PP_ALIGN.RIGHT),
                   'B': (x - 0.4, y + R + 0.02, PP_ALIGN.CENTER), 'U': (x - 0.4, y - R - 0.02 - h, PP_ALIGN.CENTER)}[side]
            dx, dy = L.get('plan_dxy', [0, 0])
            self.text(pos[0] + dx, pos[1] + dy, 0.8, h, rows, 10, align=pos[2])
        for lb in s.get('labels2d', []):
            x, y = self.q(*self.m(lb)[:2]); self.ctext(x + lb.get('dx', 0), y + lb.get('dy', 0), lb['text'], lb.get('size', 10), lb.get('color', LOADL), lb.get('w', 2.4))
        xl, yb = self.q(0, D); self.text(xl, yb + 0.1, W * self.K, 0.3, s['title'], 12, align=PP_ALIGN.CENTER)
        self.legend(plan=True)
    def door2d(self, d):
        a, b = d['span']; W, D = self.W, self.D; L = (b - a) * self.K
        if d['wall'] in ('left', 'right'):
            u = 0 if d['wall'] == 'left' else W; x, y0 = self.q(u, a); y1 = self.q(u, b)[1]
            self.shape(MSO_SHAPE.RECTANGLE, x - 0.04, y0, 0.08, y1 - y0, 'FFFFFF')
            sgn = -1 if (d['wall'] == 'left') == (d.get('swing', 'out') == 'out') else 1
            self.line(x, y1, x + sgn * L, y1, '404040', 1.5)
            self.poly2([(x + sgn * L * math.cos(t), y1 - L * math.sin(t)) for t in [math.radians(i) for i in range(0, 91, 3)]], None, '404040', 0.75, close=False)
            self.ctext(x + sgn * L * 0.55, (y0 + y1) / 2, 'Door', 9.5, w=0.6)
        else:
            v = 0 if d['wall'] == 'rear' else D; x0, y = self.q(a, v); x1 = self.q(b, v)[0]
            self.shape(MSO_SHAPE.RECTANGLE, x0, y - 0.04, x1 - x0, 0.08, 'FFFFFF')
            sgn = 1 if (d['wall'] == 'front') == (d.get('swing', 'out') == 'out') else -1
            self.line(x0, y, x0, y + sgn * L, '404040', 1.5)
            self.poly2([(x0 + L * math.sin(t), y + sgn * L * math.cos(t)) for t in [math.radians(i) for i in range(0, 91, 3)]], None, '404040', 0.75, close=False)
            self.ctext((x0 + x1) / 2, y + sgn * L * 0.55, 'Door', 9.5, w=0.6)

    def strip_effects(self):
        for sl in self.prs.slides:
            for el in sl.shapes._spTree.iter():
                if el.tag in (qn('p:sp'), qn('p:cxnSp')):
                    spPr = el.find(qn('p:spPr'))
                    if spPr is not None and spPr.find(qn('a:effectLst')) is None:
                        eff = etree.SubElement(spPr, qn('a:effectLst'))
                        for tag in ('a:scene3d', 'a:sp3d', 'a:extLst'):
                            n = spPr.find(qn(tag))
                            if n is not None: n.addprevious(eff); break
                    st = el.find(qn('p:style'))
                    if st is not None: el.remove(st)

    def check(self):
        W, D = self.W, self.D; bad = []
        for key in ('zones', 'racks', 'coolers'):
            for o in self.s.get(key, []):
                c = self.m(o)
                if len(c) >= 4 and (min(c[0], c[2]) < -0.01 or max(c[0], c[2]) > W + 0.01 or min(c[1], c[3]) < -0.01 or max(c[1], c[3]) > D + 0.01):
                    bad.append(f"{key}: {o.get('label', '')} {[round(x, 2) for x in c]} outside room {W:.2f}x{D:.2f}")
        for L in self.s['locations']:
            u, v = self.m(L)[:2]
            if not (0 <= u <= W and 0 <= v <= D): bad.append(f"Location {L['n']} ({u:.2f},{v:.2f}) outside room")
        h = self.hz
        if h['T'] <= h['max_load']: bad.append(f"Top {h['T']} m not above max load {h['max_load']} m")
        for b in bad: print('WARN', b)
        return bad

    def build(self, out):
        self.check()
        self.slide3d()
        if self.s.get('plan_slide', True): self.slide_plan()
        self.strip_effects(); self.prs.save(out)
        h = self.hz
        print(f"room {self.W:.2f} x {self.D:.2f} x {self.H:.2f} m | Top {h['T']*100:.0f} / Mid {h['M']*100:.0f} / Bot {h['B']*100:.0f} cm "
              f"(reach {h['reach']*100:.0f}, max load {h['max_load']*100:.0f}) -> {out}")


if __name__ == '__main__':
    Doc(json.load(open(sys.argv[1], encoding='utf-8'))).build(sys.argv[2])
```