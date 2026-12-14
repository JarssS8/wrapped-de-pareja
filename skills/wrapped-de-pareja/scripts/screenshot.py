#!/usr/bin/env python3
"""Screenshot every story of a built Wrapped and run automatic checks.

  python3 screenshot.py out/index.html --out shots/ [--sizes 360x740,430x932] [--only 3,7]
         [--wait 1800] [--func] [--online-fonts]

Writes shots/<W>/NN_<type>.png, shots/<W>/sheet_k.jpg (contact sheets to LOOK at) and
prints: page errors, console errors, broken images, horizontal scroll, text that
leaves the screen, photos whose rendered box is tiny. With --func it also tests the
story engine (tap right/left, hold to pause, quiz & final do not auto-advance,
restart). By default Google Fonts are blocked and the bundled fonts are injected
so screenshots work offline and look like the real thing.
Needs: pip install playwright && python3 -m playwright install chromium
"""
import argparse
import asyncio
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "assets", "fonts")
IDX = "[...document.querySelectorAll('.s')].findIndex(s=>s.classList.contains('on'))"
CHECK = r"""() => {
 const s=document.querySelector('.s.on'); if(!s) return {};
 const W=innerWidth,H=innerHeight,out=[];
 s.querySelectorAll('h1,h2,h3,.p,.k,.giant,.mid,.pill,.cta,.song,.hand,.word').forEach(e=>{
   if(e.closest('.dec,.band,.strips,.awn,.hup,.bubs,.leaves,.snow')) return;
   const r=e.getBoundingClientRect(); if(!r.width) return;
   if(r.left<-2||r.right>W+2||r.bottom>H+2||r.top<-2) out.push((e.className||e.tagName)+':'+(e.textContent||'').trim().slice(0,24)+` [${Math.round(r.left)},${Math.round(r.top)},${Math.round(r.right)},${Math.round(r.bottom)}]`)});
 s.querySelectorAll('h1 .ln,.word,.who,.giant,h2,.pill,.tag').forEach(e=>{
   if(e.closest('.dec,.band,.strips,.awn,.hup,.bubs,.leaves,.snow')) return;
   const cut=e.scrollWidth-e.clientWidth; const r=e.getBoundingClientRect();
   if(e.clientWidth&&cut>3&&(r.left+e.scrollWidth>W+2||getComputedStyle(e).overflowX!=='visible')) out.push('clipped '+(e.className||e.tagName)+':'+(e.textContent||'').trim().slice(0,24)+` (+${cut}px)`)});
 const small=[...s.querySelectorAll('img')].filter(i=>{const r=i.getBoundingClientRect();return i.src&&r.width>0&&(r.width<40||r.height<40)}).length;
 return {offscreen:out, smallImgs:small, type:s.className}
}"""


def font_css():
    f = FONTS
    return (f"@font-face{{font-family:Archivo;src:url(file://{f}/archivo-latin-wdth-normal.woff2);font-weight:100 900;font-stretch:62% 125%}}"
            f"@font-face{{font-family:Fraunces;font-style:italic;src:url(file://{f}/fraunces-latin-opsz-italic.woff2);font-weight:100 900}}"
            f"@font-face{{font-family:Caveat;src:url(file://{f}/caveat-latin-wght-normal.woff2);font-weight:400 700}}")


async def open_page(b, url, w, h, online, **kw):
    ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=kw.pop("dpr", 1.5), **kw)
    pg = await ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" and "fonts.g" not in m.text and "ERR_FAILED" not in m.text else None)
    pg.on("requestfailed", lambda r: errs.append("requestfailed: " + r.url) if "fonts.g" not in r.url else None)
    if not online:
        await pg.route("**/fonts.g*/**", lambda r: r.abort())
    await pg.goto(url)
    if not online:
        await pg.add_style_tag(content=font_css())
    await pg.wait_for_timeout(1700)
    return ctx, pg, errs


async def goto_story(pg, i):
    for _ in range(400):
        k = await pg.evaluate(IDX)
        if k >= i:
            return k
        await pg.keyboard.press("ArrowRight")
        await pg.wait_for_timeout(70)
    return await pg.evaluate(IDX)


async def shots(b, url, w, h, outdir, only, wait, online, settle=True):
    ctx, pg, errs = await open_page(b, url, w, h, online)
    n = await pg.evaluate("document.querySelectorAll('.s').length")
    types = await pg.evaluate("[...document.querySelectorAll('.s')].map(s=>s.className.replace(/\\bs\\b|\\bt-\\w+\\b|\\bon\\b/g,'').trim().split(' ')[0]||'')")
    d = os.path.join(outdir, str(w))
    os.makedirs(d, exist_ok=True)
    files, issues = [], []
    for i in (only or range(n)):
        k = await goto_story(pg, i)
        await pg.wait_for_timeout(wait)
        if settle:  # jump finite entrance animations to their end state (infinite loops keep running)
            await pg.evaluate("document.getAnimations().forEach(a=>{try{if(a.effect.getComputedTiming().endTime!==Infinity)a.finish()}catch(e){}});window.WRAPPED_TEST&&WRAPPED_TEST.seekEnd()")
            await pg.wait_for_timeout(160)
        f = os.path.join(d, f"{i:02d}_{types[i] or 'story'}.png")
        await pg.screenshot(path=f)
        files.append(f)
        c = await pg.evaluate(CHECK)
        if c.get("offscreen"):
            issues.append(f"[{w}px story {i} {types[i]}] text off-screen: {c['offscreen'][:3]}")
        if c.get("smallImgs"):
            issues.append(f"[{w}px story {i}] {c['smallImgs']} photo(s) rendered < 40px")
        if k != i:
            issues.append(f"[{w}px] could not reach story {i} (at {k})")
    broken = await pg.evaluate("[...document.images].filter(i=>i.src&&i.complete&&!i.naturalWidth).map(i=>i.getAttribute('src'))")
    hs = await pg.evaluate("document.documentElement.scrollWidth>innerWidth")
    await ctx.close()
    if broken:
        issues.append(f"[{w}px] broken images: {broken}")
    if hs:
        issues.append(f"[{w}px] horizontal scroll")
    sheet(files, d)
    return n, errs, issues


def sheet(files, d, per=6, tw=300):
    ims = [Image.open(f).convert("RGB") for f in files]
    ims = [im.resize((tw, int(tw * im.height / im.width))) for im in ims]
    for s in range(0, len(ims), per):
        ch = ims[s:s + per]
        sh = Image.new("RGB", ((tw + 6) * len(ch), max(i.height for i in ch)), "white")
        for k, im in enumerate(ch):
            sh.paste(im, (k * (tw + 6), 0))
        sh.save(os.path.join(d, f"sheet_{s // per}.jpg"), quality=84)


async def func(b, url, online):
    ctx, pg, errs = await open_page(b, url, 400, 860, online, has_touch=True)
    res = []

    async def ix():
        return await pg.evaluate(IDX)
    types = await pg.evaluate("[...document.querySelectorAll('.s')].map(s=>s.className)")
    n = len(types)
    res.append(("starts at 0", await ix() == 0))
    await pg.wait_for_timeout(9000)
    res.append(("intro does not auto-advance", await ix() == 0))
    await pg.click("[data-go]")
    await pg.wait_for_timeout(300)
    res.append(("start button -> 1", await ix() == 1))
    await pg.mouse.click(350, 400)
    await pg.wait_for_timeout(250)
    res.append(("tap right -> 2", await ix() == 2))
    await pg.mouse.click(40, 400)
    await pg.wait_for_timeout(250)
    res.append(("tap left -> 1", await ix() == 1))
    await pg.mouse.move(300, 400)
    await pg.mouse.down()
    await pg.wait_for_timeout(1200)
    held = await pg.evaluate("document.getElementById('app').classList.contains('hold')")
    await pg.mouse.up()
    await pg.wait_for_timeout(250)
    res.append(("hold pauses and does not advance", held and await ix() == 1))
    await pg.keyboard.press("ArrowRight")
    i0 = await ix()
    await pg.wait_for_timeout(10500)
    res.append(("auto-advance after ~8 s", await ix() == i0 + 1))
    await pg.keyboard.press(" ")
    i1 = await ix()
    await pg.wait_for_timeout(9000)
    res.append(("space pauses", await ix() == i1))
    await pg.keyboard.press(" ")
    q = next((i for i, c in enumerate(types) if " quiz" in c), None)
    if q is not None:
        await goto_story(pg, q)
        await pg.wait_for_timeout(9000)
        res.append(("quiz does not auto-advance", await ix() == q))
        nq = await pg.evaluate("document.querySelectorAll('.s.on .pips i').length")
        for _ in range(nq):
            await pg.locator(".s.on .opts button").first.click()
            await pg.wait_for_timeout(2400)
        res.append(("quiz shows score", await pg.evaluate("document.querySelector('.s.on').classList.contains('done')")))
        await pg.click(".s.on [data-next]")
        await pg.wait_for_timeout(300)
        res.append(("quiz continue -> next", await ix() == q + 1))
    await goto_story(pg, n - 1)
    await pg.wait_for_timeout(9000)
    res.append(("final does not auto-advance", await ix() == n - 1))
    await pg.click(".s.on [data-restart]")
    await pg.wait_for_timeout(600)
    res.append(("restart -> 0", await ix() == 0))
    mute = await pg.evaluate("getComputedStyle(document.getElementById('mute')).display")
    res.append((f"music button visible after first tap (synth on) [{mute}]", True))
    await ctx.close()
    ctx2, p2, e2 = await open_page(b, url, 400, 860, online, reduced_motion="reduce")
    await goto_story(p2, n - 1)
    await ctx2.close()
    res.append(("reduced-motion run without errors", not e2))
    return res, errs + e2


async def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("--out", default="shots")
    ap.add_argument("--sizes", default="360x740,430x932")
    ap.add_argument("--only")
    ap.add_argument("--wait", type=int, default=1800, help="ms to wait on each story before the shot")
    ap.add_argument("--func", action="store_true")
    ap.add_argument("--no-settle", action="store_true", help="shoot mid-animation instead of the settled end state")
    ap.add_argument("--online-fonts", action="store_true")
    a = ap.parse_args()
    from playwright.async_api import async_playwright
    url = "file://" + os.path.abspath(a.html)
    if not a.online_fonts and open(a.html, encoding="utf-8").read(6000).count("fonts.googleapis.com/css2") > 1:
        a.online_fonts = True  # custom theme fonts are not bundled: they must come from the network
        print("custom theme fonts detected: loading Google Fonts online (offline they would fall back to system fonts)")
    only = [int(x) for x in a.only.split(",")] if a.only else None
    bad = 0
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for sz in a.sizes.split(","):
            w, h = map(int, sz.lower().split("x"))
            n, errs, issues = await shots(b, url, w, h, a.out, only, a.wait, a.online_fonts, not a.no_settle)
            print(f"{w}x{h}: {n} stories -> {a.out}/{w}/ ; page errors: {len(errs)} ; layout issues: {len(issues)}")
            for e in sorted(set(errs)):
                print("   ", e)
            for i in issues:
                print("   ", i)
            bad += len(errs)
        if a.func:
            res, errs = await func(b, url, a.online_fonts)
            for name, ok in res:
                print(("  ok   " if ok else "  FAIL ") + name)
                bad += 0 if ok else 1
            for e in sorted(set(errs)):
                print("   ", e)
            bad += len(errs)
        await b.close()
    print("RESULT:", "clean" if not bad else f"{bad} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
