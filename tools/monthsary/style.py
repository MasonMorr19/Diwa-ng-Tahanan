"""Look of the monthsary tiles: 1080x1350 (Instagram 4:5), hearth colours, large type. FONT_B64 is filled in."""

CSS = """
@font-face{font-family:'PH Script';src:url(data:font/ttf;base64,FONT_B64);size-adjust:140%}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#d9cfc4;font-family:Inter,'Segoe UI',Arial,'PH Script',sans-serif;color:#2b1b20}
.tile{width:1080px;height:1350px;margin:0 auto 40px;position:relative;overflow:hidden;background:#fbf3e6;
  padding:84px 84px 0;display:flex;flex-direction:column}
.tile:before{content:'';position:absolute;right:-180px;top:-180px;width:460px;height:460px;border-radius:50%;
  background:radial-gradient(circle,#f2c7cf 0,#f2c7cf00 70%)}
.top{display:flex;justify-content:space-between;font-size:28px;letter-spacing:3px;text-transform:uppercase;color:#a07a2c;font-weight:600;position:relative}
h1{font-family:Georgia,Caladea,'DejaVu Serif',serif;font-size:84px;line-height:1.08;color:#7a1f3d;margin-top:44px;position:relative}
.sub{font-size:36px;line-height:1.3;color:#6b5a5e;margin-top:20px}
.script{font-family:'PH Script';font-size:92px;color:#7a1f3d;margin:24px 0 0;line-height:1.45;overflow-wrap:anywhere}
.rows{margin-top:36px;display:flex;flex-direction:column;gap:22px}
.row{display:flex;gap:22px;align-items:flex-start;border-left:8px solid #c9a24a;padding:6px 0 6px 24px}
.row .t{font-size:44px;font-weight:700;color:#2b1b20;line-height:1.2}
.row .e{font-size:30px;color:#6b5a5e;margin-top:6px;line-height:1.3}
.row.BIS{border-color:#2f7d6d}.row.KAP{border-color:#c2582f}.row.BAY{border-color:#7a1f3d}.row.EN{border-color:#8f8a86}
.row .t.bayt{font-family:'PH Script';font-weight:400;font-size:52px}
.chip{flex:none;font-size:20px;letter-spacing:2px;text-transform:uppercase;padding:8px 0;border-radius:30px;background:#efe2cc;color:#7a5a1c;margin-top:10px;width:190px;text-align:center}
.compact .row .t{font-size:34px}.compact .row .e{font-size:25px;margin-top:2px}.compact .rows{gap:12px;margin-top:28px}
.compact h1{font-size:72px}.compact .note{margin-top:22px;font-size:28px}
.note{font-size:32px;line-height:1.4;color:#3e2c31;margin-top:34px}
.rose{margin-top:auto;background:#7a1f3d;color:#fbf3e6;margin-left:-84px;margin-right:-84px;padding:40px 84px 34px}
.rose .t{font-family:Georgia,Caladea,'DejaVu Serif',serif;font-size:44px;line-height:1.25}
.rose .t:before{content:'\\1F339  '}
.rose .e{font-size:28px;opacity:.85;margin-top:8px}
.rose .f{font-size:22px;letter-spacing:3px;text-transform:uppercase;opacity:.7;margin-top:22px;display:flex;justify-content:space-between}
.cover{background:#7a1f3d;color:#fbf3e6;justify-content:center;text-align:center;padding-bottom:200px}
.cover:before{background:radial-gradient(circle,#c9a24a55 0,#c9a24a00 70%)}
.cover .top{position:absolute;top:84px;left:84px;right:84px;color:#e9cf8f}
.cover h1{color:#fbf3e6;font-size:96px}.cover .sub{color:#f2d9de;font-size:42px}
.cover .script{color:#e9cf8f;font-size:150px;margin:40px 0 10px;overflow-wrap:anywhere}
.cover .note{color:#f2d9de;font-size:34px}
.cover .rose{position:absolute;bottom:0;left:0;right:0;margin:0;background:#5e1730;text-align:left}
.wheel{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:26px}
.wm{background:#fff8ec;border-radius:20px;padding:10px 22px;border:3px solid #efe2cc}
.wm.now{background:#7a1f3d;color:#fbf3e6;border-color:#7a1f3d}
.wm b{font-size:32px;font-family:Georgia,Caladea,serif}.wm i{font-style:normal;float:right;font-size:28px;color:#a07a2c;font-weight:700}
.wm.now i{color:#e9cf8f}.wm div{font-size:23px;margin-top:4px;opacity:.85;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
"""
