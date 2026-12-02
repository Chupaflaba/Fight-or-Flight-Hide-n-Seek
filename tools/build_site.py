#!/usr/bin/env python3
"""Builds the whole website (index, one page per killer, site.css) from the game's own killer menu.

Usage:  python build_site.py "<path>\\cl_killer_menu.lua" <output folder> ["<path>\\cl_class_menu.lua"]

Everything on the killer pages (names, roles, difficulty, stats, abilities, overview) is read from
cl_killer_menu.lua, so the site always matches the in-game menu. Spinning models are optional video files
named models/<slug>.webm (and .mp4) inside the output folder; a killer without one shows a big initial.
"""
import html, os, re, sys
from lupa import LuaRuntime

REPO = "https://github.com/Chupaflaba/Fight-or-Flight-Hide-n-Seek"
DISCORD = "https://discord.gg/nKmsM5a2TQ"
INSTALLER = "FightOrFlight_Installer.exe"
SITE_NAME = "Fight or Flight : Hide N Seek"
LEDE = ("Fight or Flight : Hide n Seek is a game mode that adds various mechanics to the standard Gmod Hide n Seek experience! "
        "Most notable are the classes for hiders, killer rebalancing, various movement mechanics, and balancing of the game mode overall.")


def grab(src, name):
    m = re.search(r"^local %s\s*=\s*\{" % name, src, re.M)
    if not m:
        sys.exit("table %s not found" % name)
    i = m.end() - 1
    end = src.index("\n}", i) + 2
    return src[i:end]


def load_tables(path):
    src = open(path, encoding="utf-8", errors="replace").read()
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute('setmetatable(_G, {__index = function() return "x" end})')
    out = {}
    for name in ("KILLER_DIFFICULTY", "KILLER_ROLES", "KILLER_DESCRIPTIONS", "KILLER_INFOGRAPHICS"):
        out[name] = lua.eval("(function() return %s end)()" % grab(src, name))
    return out


HIDER_ORDER = ["survivor", "inhuman", "terrorist", "doctor", "boxer", "recon", "rogue", "alien", "juggernaut"]


def load_class_tables(path):
    src = open(path, encoding="utf-8", errors="replace").read()
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute('setmetatable(_G, {__index = function() return "x" end})')
    lua.execute("Color = function() return 0 end")
    out = {}
    for name in ("CLASS_DIFFICULTY", "CLASS_DESCRIPTIONS", "CLASS_INFOGRAPHICS"):
        out[name] = lua.eval("(function() return %s end)()" % grab(src, name))
    return out


def to_py(t):
    if hasattr(t, "items"):
        keys = list(t.keys())
        if keys and all(isinstance(k, int) for k in keys):
            return [to_py(t[k]) for k in sorted(keys)]
        return {k: to_py(v) for k, v in t.items()}
    return t


def slug(name):
    s = name.replace(".", "")
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return re.sub(r"^the-", "", s)


def esc(s):
    return html.escape(str(s), quote=True)


def clean(s):
    return re.sub(r"[ \t]+", " ", str(s)).strip()


CSS = """/* Layout: one dark column. Huge condensed wordmark, killer cards, a stage for the spinning model. */
:root {
  --bg: #120f0f;
  --panel: #221c1c;
  --panel-hot: #322929;
  --line: #423636;
  --red: #8c1414;
  --red-hot: #b41e1e;
  --accent: #f05a5a;
  --text: #ebebeb;
  --muted: #a39a9a;
  --ability: #ff2828;
  --stat: #5ae66e;
  --star: #ffc828;
  --star-off: #504b4b;
  --role-executioner: #eb4646;
  --role-pursuer: #ff7319;
  --role-anomaly: #78ff32;
  --display: "Big Shoulders Display", "Arial Narrow", Impact, sans-serif;
  --body: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  color-scheme: dark;
}
* { box-sizing: border-box; }
/* Textured background: fine film grain over a dark red glow at the top and a shadow at the bottom (CSS only, no image file) */
html {
  background-color: var(--bg);
  background-image:
    radial-gradient(ellipse 90% 55% at 50% -8%, rgba(150, 24, 24, .22), transparent 70%),
    radial-gradient(ellipse 120% 60% at 50% 115%, rgba(0, 0, 0, .55), transparent 65%),
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='240'%3E%3Cfilter id='n' x='0' y='0' width='100%25' height='100%25'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.09'/%3E%3C/svg%3E");
  background-attachment: fixed, fixed, scroll;
  scroll-behavior: smooth;
}
body {
  margin: 0;
  background: transparent;
  color: var(--text);
  font: 400 16px/1.6 var(--body);
  padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px));
}
a { color: inherit; }
.wrap { max-width: 980px; margin: 0 auto; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
code { font-size: .9em; background: var(--panel); padding: 1px 6px; border-radius: 3px; }

.top { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding-block: 20px; }
.mark { font: 800 1.15rem/1 var(--display); letter-spacing: .08em; text-transform: uppercase; text-decoration: none; }
.mark span { color: var(--accent); }
.top a.link { font-size: .9rem; color: var(--muted); text-decoration: none; border-bottom: 1px solid var(--line); padding-bottom: 2px; }
.top .howlink { margin-left: 28px; margin-right: auto; }
.top { flex-wrap: wrap; }
.top a.link:hover { color: var(--text); border-color: var(--accent); }

.hero { padding-block: 56px 64px; border-top: 1px solid var(--line); }
.hero h1 { margin: 0; font: 900 clamp(3.4rem, 15vw, 9.5rem)/.86 var(--display); text-transform: uppercase; letter-spacing: -.01em; text-wrap: balance; }
.hero h1 .or { color: var(--accent); }
/* Blood splatter painted only inside the letters of Fight / Flight */
.hero h1 .blood {
  background-color: var(--text);
  background-image: url("data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%20400%20200'%20preserveAspectRatio='none'%3E%3Cdefs%3E%3Cfilter%20id='r'%20x='-25%25'%20y='-25%25'%20width='150%25'%20height='150%25'%3E%3CfeTurbulence%20type='fractalNoise'%20baseFrequency='.09'%20numOctaves='4'%20seed='9'%20result='n'/%3E%3CfeDisplacementMap%20in='SourceGraphic'%20in2='n'%20scale='11'/%3E%3C/filter%3E%3Cfilter%20id='t'%20x='0'%20y='0'%20width='100%25'%20height='100%25'%3E%3CfeTurbulence%20type='fractalNoise'%20baseFrequency='.5'%20numOctaves='2'%20seed='3'/%3E%3CfeColorMatrix%20values='0%200%200%200%20.25%20%200%200%200%200%200%20%200%200%200%200%200%20%200%200%200%20.7%20-.15'/%3E%3C/filter%3E%3Cfilter%20id='b'%3E%3CfeGaussianBlur%20stdDeviation='1.2'/%3E%3C/filter%3E%3CradialGradient%20id='g'%20cx='45%25'%20cy='40%25'%20r='70%25'%3E%3Cstop%20offset='0'%20stop-color='%23b3141a'/%3E%3Cstop%20offset='.55'%20stop-color='%238a0c10'/%3E%3Cstop%20offset='1'%20stop-color='%234a0508'/%3E%3C/radialGradient%3E%3C/defs%3E%3Cg%20filter='url%28%23r%29'%3E%3Cg%20fill='%234a0508'%20transform='translate%280.8%201.2%29'%20opacity='.9'%3E%3Ccircle%20cx='70'%20cy='70'%20r='22'/%3E%3Cellipse%20cx='136.8'%20cy='65.8'%20rx='2.5'%20ry='1.1'%20transform='rotate%28-4%20136.8%2065.8%29'/%3E%3Cellipse%20cx='105.8'%20cy='101.8'%20rx='2.1'%20ry='0.9'%20transform='rotate%2846%20105.8%20101.8%29'/%3E%3Cellipse%20cx='99.5'%20cy='68.3'%20rx='2.6'%20ry='1.6'%20transform='rotate%28-4%2099.5%2068.3%29'/%3E%3Cellipse%20cx='131.4'%20cy='64.2'%20rx='2.4'%20ry='1.6'%20transform='rotate%28-6%20131.4%2064.2%29'/%3E%3Cellipse%20cx='46.5'%20cy='112.1'%20rx='2.9'%20ry='1.7'%20transform='rotate%28115%2046.5%20112.1%29'/%3E%3Cellipse%20cx='93.5'%20cy='79.4'%20rx='3.7'%20ry='2.4'%20transform='rotate%2825%2093.5%2079.4%29'/%3E%3Cellipse%20cx='89.5'%20cy='85.4'%20rx='4.9'%20ry='2.2'%20transform='rotate%2843%2089.5%2085.4%29'/%3E%3Cellipse%20cx='105.2'%20cy='114.7'%20rx='3.3'%20ry='1.3'%20transform='rotate%2856%20105.2%20114.7%29'/%3E%3Cellipse%20cx='114.9'%20cy='61.8'%20rx='3.9'%20ry='1.2'%20transform='rotate%28-12%20114.9%2061.8%29'/%3E%3Cellipse%20cx='127.9'%20cy='103.8'%20rx='4.1'%20ry='1.5'%20transform='rotate%2834%20127.9%20103.8%29'/%3E%3Cellipse%20cx='104.7'%20cy='83.9'%20rx='2.5'%20ry='0.9'%20transform='rotate%2825%20104.7%2083.9%29'/%3E%3Cellipse%20cx='94.7'%20cy='100.3'%20rx='5.7'%20ry='2.7'%20transform='rotate%2855%2094.7%20100.3%29'/%3E%3Cellipse%20cx='68.5'%20cy='91.5'%20rx='4.3'%20ry='1.4'%20transform='rotate%2893%2068.5%2091.5%29'/%3E%3Cellipse%20cx='114.1'%20cy='82.5'%20rx='6.2'%20ry='2.9'%20transform='rotate%2818%20114.1%2082.5%29'/%3E%3Cellipse%20cx='86.5'%20cy='119.4'%20rx='1.4'%20ry='0.9'%20transform='rotate%2874%2086.5%20119.4%29'/%3E%3Cellipse%20cx='93.7'%20cy='97.7'%20rx='8.8'%20ry='3.2'%20transform='rotate%2854%2093.7%2097.7%29'/%3E%3Cellipse%20cx='88.4'%20cy='90.0'%20rx='2.6'%20ry='0.9'%20transform='rotate%2852%2088.4%2090.0%29'/%3E%3Cellipse%20cx='91.2'%20cy='91.8'%20rx='5.1'%20ry='2.3'%20transform='rotate%2850%2091.2%2091.8%29'/%3E%3Cellipse%20cx='88.8'%20cy='91.2'%20rx='4.2'%20ry='2.6'%20transform='rotate%2853%2088.8%2091.2%29'/%3E%3Cellipse%20cx='76.2'%20cy='107.3'%20rx='2.1'%20ry='1.1'%20transform='rotate%2882%2076.2%20107.3%29'/%3E%3Cellipse%20cx='69.8'%20cy='103.2'%20rx='5.4'%20ry='3.0'%20transform='rotate%2890%2069.8%20103.2%29'/%3E%3Cellipse%20cx='109.3'%20cy='84.9'%20rx='7.0'%20ry='2.8'%20transform='rotate%2824%20109.3%2084.9%29'/%3E%3Cellipse%20cx='57.5'%20cy='97.7'%20rx='3.9'%20ry='1.4'%20transform='rotate%28111%2057.5%2097.7%29'/%3E%3Cellipse%20cx='69.8'%20cy='104.1'%20rx='2.1'%20ry='1.4'%20transform='rotate%2890%2069.8%20104.1%29'/%3E%3Cellipse%20cx='82.7'%20cy='98.9'%20rx='4.8'%20ry='2.3'%20transform='rotate%2870%2082.7%2098.9%29'/%3E%3Cellipse%20cx='95.1'%20cy='102.5'%20rx='6.6'%20ry='2.9'%20transform='rotate%2857%2095.1%20102.5%29'/%3E%3Ccircle%20cx='215'%20cy='62'%20r='14'/%3E%3Cellipse%20cx='216.8'%20cy='43.9'%20rx='2.8'%20ry='0.9'%20transform='rotate%28-85%20216.8%2043.9%29'/%3E%3Cellipse%20cx='236.4'%20cy='33.7'%20rx='1.6'%20ry='0.9'%20transform='rotate%28-57%20236.4%2033.7%29'/%3E%3Cellipse%20cx='233.1'%20cy='51.8'%20rx='6.5'%20ry='2.2'%20transform='rotate%28-34%20233.1%2051.8%29'/%3E%3Cellipse%20cx='207.3'%20cy='34.4'%20rx='1.6'%20ry='1.0'%20transform='rotate%28-103%20207.3%2034.4%29'/%3E%3Cellipse%20cx='229.8'%20cy='76.9'%20rx='3.3'%20ry='1.7'%20transform='rotate%2850%20229.8%2076.9%29'/%3E%3Cellipse%20cx='254.2'%20cy='56.6'%20rx='1.9'%20ry='1.0'%20transform='rotate%28-9%20254.2%2056.6%29'/%3E%3Cellipse%20cx='233.0'%20cy='60.4'%20rx='2.7'%20ry='1.1'%20transform='rotate%28-6%20233.0%2060.4%29'/%3E%3Cellipse%20cx='253.9'%20cy='71.6'%20rx='1.8'%20ry='1.0'%20transform='rotate%2816%20253.9%2071.6%29'/%3E%3Cellipse%20cx='231.3'%20cy='59.5'%20rx='2.7'%20ry='1.2'%20transform='rotate%28-10%20231.3%2059.5%29'/%3E%3Cellipse%20cx='228.8'%20cy='52.4'%20rx='2.1'%20ry='1.0'%20transform='rotate%28-39%20228.8%2052.4%29'/%3E%3Cellipse%20cx='234.2'%20cy='46.4'%20rx='5.9'%20ry='1.9'%20transform='rotate%28-44%20234.2%2046.4%29'/%3E%3Cellipse%20cx='243.3'%20cy='44.5'%20rx='3.1'%20ry='1.3'%20transform='rotate%28-36%20243.3%2044.5%29'/%3E%3Cellipse%20cx='230.3'%20cy='56.4'%20rx='6.3'%20ry='2.4'%20transform='rotate%28-23%20230.3%2056.4%29'/%3E%3Cellipse%20cx='255.5'%20cy='48.0'%20rx='2.3'%20ry='0.9'%20transform='rotate%28-22%20255.5%2048.0%29'/%3E%3Cellipse%20cx='219.7'%20cy='40.9'%20rx='3.2'%20ry='2.1'%20transform='rotate%28-79%20219.7%2040.9%29'/%3E%3Cellipse%20cx='244.3'%20cy='51.5'%20rx='4.3'%20ry='1.4'%20transform='rotate%28-23%20244.3%2051.5%29'/%3E%3Cellipse%20cx='247.7'%20cy='44.2'%20rx='2.7'%20ry='1.3'%20transform='rotate%28-33%20247.7%2044.2%29'/%3E%3Cellipse%20cx='222.7'%20cy='32.3'%20rx='4.3'%20ry='1.5'%20transform='rotate%28-78%20222.7%2032.3%29'/%3E%3Cellipse%20cx='224.2'%20cy='28.1'%20rx='2.3'%20ry='0.9'%20transform='rotate%28-77%20224.2%2028.1%29'/%3E%3Ccircle%20cx='335'%20cy='112'%20r='26'/%3E%3Cellipse%20cx='284.8'%20cy='114.5'%20rx='6.0'%20ry='2.4'%20transform='rotate%28177%20284.8%20114.5%29'/%3E%3Cellipse%20cx='253.0'%20cy='101.7'%20rx='5.1'%20ry='1.9'%20transform='rotate%28188%20253.0%20101.7%29'/%3E%3Cellipse%20cx='285.1'%20cy='118.9'%20rx='7.0'%20ry='2.9'%20transform='rotate%28171%20285.1%20118.9%29'/%3E%3Cellipse%20cx='333.2'%20cy='141.2'%20rx='5.2'%20ry='3.6'%20transform='rotate%2893%20333.2%20141.2%29'/%3E%3Cellipse%20cx='273.8'%20cy='120.3'%20rx='3.2'%20ry='1.8'%20transform='rotate%28171%20273.8%20120.3%29'/%3E%3Cellipse%20cx='289.0'%20cy='148.2'%20rx='5.4'%20ry='2.9'%20transform='rotate%28137%20289.0%20148.2%29'/%3E%3Cellipse%20cx='322.6'%20cy='135.7'%20rx='5.0'%20ry='1.9'%20transform='rotate%28114%20322.6%20135.7%29'/%3E%3Cellipse%20cx='264.4'%20cy='140.5'%20rx='3.6'%20ry='1.7'%20transform='rotate%28155%20264.4%20140.5%29'/%3E%3Cellipse%20cx='259.5'%20cy='126.4'%20rx='2.6'%20ry='1.0'%20transform='rotate%28167%20259.5%20126.4%29'/%3E%3Cellipse%20cx='266.7'%20cy='133.6'%20rx='7.2'%20ry='2.4'%20transform='rotate%28160%20266.7%20133.6%29'/%3E%3Cellipse%20cx='284.6'%20cy='111.5'%20rx='4.7'%20ry='2.4'%20transform='rotate%28181%20284.6%20111.5%29'/%3E%3Cellipse%20cx='261.0'%20cy='119.5'%20rx='5.9'%20ry='2.2'%20transform='rotate%28173%20261.0%20119.5%29'/%3E%3Cellipse%20cx='254.6'%20cy='115.8'%20rx='1.5'%20ry='0.9'%20transform='rotate%28177%20254.6%20115.8%29'/%3E%3Cellipse%20cx='311.4'%20cy='140.8'%20rx='5.3'%20ry='2.1'%20transform='rotate%28125%20311.4%20140.8%29'/%3E%3Cellipse%20cx='283.4'%20cy='130.9'%20rx='4.2'%20ry='1.4'%20transform='rotate%28157%20283.4%20130.9%29'/%3E%3Cellipse%20cx='301.2'%20cy='110.3'%20rx='2.7'%20ry='0.9'%20transform='rotate%28183%20301.2%20110.3%29'/%3E%3Cellipse%20cx='308.7'%20cy='127.6'%20rx='8.5'%20ry='3.5'%20transform='rotate%28145%20308.7%20127.6%29'/%3E%3Cellipse%20cx='315.7'%20cy='132.5'%20rx='2.8'%20ry='1.3'%20transform='rotate%28129%20315.7%20132.5%29'/%3E%3Cellipse%20cx='305.9'%20cy='102.5'%20rx='7.3'%20ry='4.0'%20transform='rotate%28201%20305.9%20102.5%29'/%3E%3Cellipse%20cx='277.4'%20cy='134.7'%20rx='4.1'%20ry='1.6'%20transform='rotate%28155%20277.4%20134.7%29'/%3E%3Cellipse%20cx='275.5'%20cy='133.9'%20rx='7.8'%20ry='2.5'%20transform='rotate%28157%20275.5%20133.9%29'/%3E%3Cellipse%20cx='292.3'%20cy='141.8'%20rx='1.5'%20ry='1.1'%20transform='rotate%28141%20292.3%20141.8%29'/%3E%3Cellipse%20cx='299.8'%20cy='148.0'%20rx='4.6'%20ry='2.6'%20transform='rotate%28130%20299.8%20148.0%29'/%3E%3Cellipse%20cx='280.1'%20cy='144.8'%20rx='4.3'%20ry='1.7'%20transform='rotate%28145%20280.1%20144.8%29'/%3E%3Cellipse%20cx='264.9'%20cy='114.4'%20rx='3.8'%20ry='1.3'%20transform='rotate%28178%20264.9%20114.4%29'/%3E%3Cellipse%20cx='260.1'%20cy='135.0'%20rx='2.8'%20ry='1.7'%20transform='rotate%28160%20260.1%20135.0%29'/%3E%3Cellipse%20cx='292.7'%20cy='140.6'%20rx='7.3'%20ry='2.4'%20transform='rotate%28141%20292.7%20140.6%29'/%3E%3Cellipse%20cx='296.9'%20cy='168.7'%20rx='6.2'%20ry='2.0'%20transform='rotate%28120%20296.9%20168.7%29'/%3E%3Cellipse%20cx='280.4'%20cy='114.0'%20rx='4.4'%20ry='2.5'%20transform='rotate%28178%20280.4%20114.0%29'/%3E%3Cellipse%20cx='286.8'%20cy='147.9'%20rx='4.1'%20ry='2.3'%20transform='rotate%28139%20286.8%20147.9%29'/%3E%3Ccircle%20cx='150'%20cy='145'%20r='11'/%3E%3Cellipse%20cx='173.0'%20cy='124.9'%20rx='3.1'%20ry='1.0'%20transform='rotate%28-46%20173.0%20124.9%29'/%3E%3Cellipse%20cx='164.6'%20cy='133.5'%20rx='4.6'%20ry='1.6'%20transform='rotate%28-43%20164.6%20133.5%29'/%3E%3Cellipse%20cx='170.5'%20cy='144.6'%20rx='2.0'%20ry='0.9'%20transform='rotate%28-1%20170.5%20144.6%29'/%3E%3Cellipse%20cx='168.2'%20cy='132.1'%20rx='2.6'%20ry='0.9'%20transform='rotate%28-40%20168.2%20132.1%29'/%3E%3Cellipse%20cx='164.0'%20cy='143.9'%20rx='2.9'%20ry='1.7'%20transform='rotate%28-5%20164.0%20143.9%29'/%3E%3Cellipse%20cx='165.1'%20cy='141.1'%20rx='2.1'%20ry='0.9'%20transform='rotate%28-17%20165.1%20141.1%29'/%3E%3Cellipse%20cx='164.8'%20cy='166.2'%20rx='2.8'%20ry='1.1'%20transform='rotate%2859%20164.8%20166.2%29'/%3E%3Cellipse%20cx='173.6'%20cy='165.8'%20rx='1.6'%20ry='0.9'%20transform='rotate%2846%20173.6%20165.8%29'/%3E%3Cellipse%20cx='174.5'%20cy='144.7'%20rx='2.4'%20ry='0.9'%20transform='rotate%28-1%20174.5%20144.7%29'/%3E%3Cellipse%20cx='180.8'%20cy='138.9'%20rx='1.8'%20ry='0.9'%20transform='rotate%28-13%20180.8%20138.9%29'/%3E%3Cellipse%20cx='170.2'%20cy='139.4'%20rx='4.3'%20ry='1.4'%20transform='rotate%28-18%20170.2%20139.4%29'/%3E%3Cellipse%20cx='180.6'%20cy='158.5'%20rx='2.2'%20ry='0.9'%20transform='rotate%2827%20180.6%20158.5%29'/%3E%3Cellipse%20cx='155.6'%20cy='158.8'%20rx='2.9'%20ry='1.3'%20transform='rotate%2871%20155.6%20158.8%29'/%3E%3Cellipse%20cx='184.3'%20cy='147.8'%20rx='1.9'%20ry='0.9'%20transform='rotate%286%20184.3%20147.8%29'/%3E%3Cellipse%20cx='180.5'%20cy='148.1'%20rx='2.1'%20ry='0.9'%20transform='rotate%287%20180.5%20148.1%29'/%3E%3Cellipse%20cx='174.6'%20cy='147.7'%20rx='2.8'%20ry='0.9'%20transform='rotate%287%20174.6%20147.7%29'/%3E%3Ccircle%20cx='285'%20cy='34'%20r='8'/%3E%3Cellipse%20cx='297.9'%20cy='51.5'%20rx='2.0'%20ry='0.9'%20transform='rotate%2858%20297.9%2051.5%29'/%3E%3Cellipse%20cx='284.1'%20cy='53.2'%20rx='2.0'%20ry='0.9'%20transform='rotate%2892%20284.1%2053.2%29'/%3E%3Cellipse%20cx='284.3'%20cy='46.2'%20rx='2.3'%20ry='0.9'%20transform='rotate%2893%20284.3%2046.2%29'/%3E%3Cellipse%20cx='287.5'%20cy='52.6'%20rx='1.6'%20ry='0.9'%20transform='rotate%2884%20287.5%2052.6%29'/%3E%3Cellipse%20cx='291.2'%20cy='43.6'%20rx='2.1'%20ry='1.1'%20transform='rotate%2861%20291.2%2043.6%29'/%3E%3Cellipse%20cx='293.1'%20cy='40.2'%20rx='1.9'%20ry='1.2'%20transform='rotate%2842%20293.1%2040.2%29'/%3E%3Cellipse%20cx='281.0'%20cy='48.5'%20rx='1.6'%20ry='0.9'%20transform='rotate%28103%20281.0%2048.5%29'/%3E%3Cellipse%20cx='297.5'%20cy='41.6'%20rx='2.1'%20ry='0.9'%20transform='rotate%2836%20297.5%2041.6%29'/%3E%3Cellipse%20cx='290.5'%20cy='42.9'%20rx='2.3'%20ry='0.9'%20transform='rotate%2862%20290.5%2042.9%29'/%3E%3Cellipse%20cx='301.7'%20cy='47.6'%20rx='2.6'%20ry='0.9'%20transform='rotate%2844%20301.7%2047.6%29'/%3E%3Cellipse%20cx='295.1'%20cy='41.0'%20rx='3.2'%20ry='1.1'%20transform='rotate%2839%20295.1%2041.0%29'/%3E%3Cellipse%20cx='284.7'%20cy='46.2'%20rx='2.1'%20ry='1.2'%20transform='rotate%2891%20284.7%2046.2%29'/%3E%3Cellipse%20cx='300.4'%20cy='51.4'%20rx='1.5'%20ry='0.9'%20transform='rotate%2853%20300.4%2051.4%29'/%3E%3Cellipse%20cx='289.1'%20cy='44.9'%20rx='2.6'%20ry='0.9'%20transform='rotate%2872%20289.1%2044.9%29'/%3E%3Ccircle%20cx='32'%20cy='150'%20r='9'/%3E%3Cellipse%20cx='47.1'%20cy='158.5'%20rx='1.8'%20ry='1.1'%20transform='rotate%2833%2047.1%20158.5%29'/%3E%3Cellipse%20cx='37.9'%20cy='142.4'%20rx='2.4'%20ry='0.9'%20transform='rotate%28-56%2037.9%20142.4%29'/%3E%3Cellipse%20cx='58.7'%20cy='154.1'%20rx='1.4'%20ry='0.9'%20transform='rotate%2810%2058.7%20154.1%29'/%3E%3Cellipse%20cx='38.6'%20cy='134.3'%20rx='1.7'%20ry='1.0'%20transform='rotate%28-70%2038.6%20134.3%29'/%3E%3Cellipse%20cx='43.0'%20cy='146.8'%20rx='1.3'%20ry='0.9'%20transform='rotate%28-19%2043.0%20146.8%29'/%3E%3Cellipse%20cx='44.5'%20cy='135.8'%20rx='1.6'%20ry='0.9'%20transform='rotate%28-53%2044.5%20135.8%29'/%3E%3Cellipse%20cx='44.3'%20cy='144.1'%20rx='4.2'%20ry='1.3'%20transform='rotate%28-29%2044.3%20144.1%29'/%3E%3Cellipse%20cx='43.5'%20cy='149.2'%20rx='3.4'%20ry='1.5'%20transform='rotate%28-5%2043.5%20149.2%29'/%3E%3Cellipse%20cx='54.4'%20cy='141.7'%20rx='2.0'%20ry='0.9'%20transform='rotate%28-23%2054.4%20141.7%29'/%3E%3Cellipse%20cx='45.6'%20cy='135.9'%20rx='2.4'%20ry='0.9'%20transform='rotate%28-50%2045.6%20135.9%29'/%3E%3Cellipse%20cx='56.3'%20cy='142.3'%20rx='2.0'%20ry='0.9'%20transform='rotate%28-20%2056.3%20142.3%29'/%3E%3Cellipse%20cx='45.2'%20cy='146.1'%20rx='2.1'%20ry='0.9'%20transform='rotate%28-19%2045.2%20146.1%29'/%3E%3Cellipse%20cx='38.9'%20cy='143.2'%20rx='4.4'%20ry='1.5'%20transform='rotate%28-49%2038.9%20143.2%29'/%3E%3Cellipse%20cx='50.0'%20cy='139.4'%20rx='2.2'%20ry='0.9'%20transform='rotate%28-35%2050.0%20139.4%29'/%3E%3Cellipse%20cx='36.3'%20cy='133.7'%20rx='3.3'%20ry='1.2'%20transform='rotate%28-77%2036.3%20133.7%29'/%3E%3Ccircle%20cx='382'%20cy='42'%20r='7'/%3E%3Cellipse%20cx='375.3'%20cy='56.9'%20rx='2.6'%20ry='0.9'%20transform='rotate%28111%20375.3%2056.9%29'/%3E%3Cellipse%20cx='368.2'%20cy='41.2'%20rx='2.8'%20ry='0.9'%20transform='rotate%28184%20368.2%2041.2%29'/%3E%3Cellipse%20cx='379.9'%20cy='58.1'%20rx='2.4'%20ry='0.9'%20transform='rotate%2896%20379.9%2058.1%29'/%3E%3Cellipse%20cx='386.0'%20cy='48.9'%20rx='2.0'%20ry='0.9'%20transform='rotate%2864%20386.0%2048.9%29'/%3E%3Cellipse%20cx='368.1'%20cy='50.6'%20rx='1.6'%20ry='0.9'%20transform='rotate%28144%20368.1%2050.6%29'/%3E%3Cellipse%20cx='372.3'%20cy='58.4'%20rx='1.8'%20ry='0.9'%20transform='rotate%28117%20372.3%2058.4%29'/%3E%3Cellipse%20cx='381.3'%20cy='55.3'%20rx='2.9'%20ry='0.9'%20transform='rotate%2893%20381.3%2055.3%29'/%3E%3Cellipse%20cx='385.0'%20cy='56.5'%20rx='2.5'%20ry='0.9'%20transform='rotate%2880%20385.0%2056.5%29'/%3E%3Cellipse%20cx='373.2'%20cy='54.3'%20rx='1.7'%20ry='0.9'%20transform='rotate%28121%20373.2%2054.3%29'/%3E%3Cellipse%20cx='376.4'%20cy='52.7'%20rx='1.6'%20ry='0.9'%20transform='rotate%28114%20376.4%2052.7%29'/%3E%3Cellipse%20cx='379.1'%20cy='51.6'%20rx='2.5'%20ry='1.1'%20transform='rotate%28104%20379.1%2051.6%29'/%3E%3Cellipse%20cx='373.3'%20cy='52.7'%20rx='2.2'%20ry='0.9'%20transform='rotate%28125%20373.3%2052.7%29'/%3E%3Cellipse%20cx='363.6'%20cy='47.9'%20rx='2.2'%20ry='0.9'%20transform='rotate%28159%20363.6%2047.9%29'/%3E%3Ccircle%20cx='255'%20cy='150'%20r='10'/%3E%3Cellipse%20cx='228.2'%20cy='146.9'%20rx='2.8'%20ry='0.9'%20transform='rotate%28188%20228.2%20146.9%29'/%3E%3Cellipse%20cx='241.8'%20cy='144.0'%20rx='2.9'%20ry='1.2'%20transform='rotate%28208%20241.8%20144.0%29'/%3E%3Cellipse%20cx='245.1'%20cy='143.2'%20rx='3.7'%20ry='1.7'%20transform='rotate%28219%20245.1%20143.2%29'/%3E%3Cellipse%20cx='239.0'%20cy='158.8'%20rx='2.3'%20ry='0.9'%20transform='rotate%28147%20239.0%20158.8%29'/%3E%3Cellipse%20cx='232.0'%20cy='149.3'%20rx='2.4'%20ry='0.9'%20transform='rotate%28182%20232.0%20149.3%29'/%3E%3Cellipse%20cx='238.6'%20cy='148.2'%20rx='1.5'%20ry='0.9'%20transform='rotate%28188%20238.6%20148.2%29'/%3E%3Cellipse%20cx='228.8'%20cy='144.4'%20rx='2.7'%20ry='0.9'%20transform='rotate%28194%20228.8%20144.4%29'/%3E%3Cellipse%20cx='223.6'%20cy='145.8'%20rx='1.4'%20ry='0.9'%20transform='rotate%28189%20223.6%20145.8%29'/%3E%3Cellipse%20cx='224.9'%20cy='150.5'%20rx='2.0'%20ry='0.9'%20transform='rotate%28179%20224.9%20150.5%29'/%3E%3Cellipse%20cx='236.2'%20cy='139.9'%20rx='3.3'%20ry='1.2'%20transform='rotate%28212%20236.2%20139.9%29'/%3E%3Cellipse%20cx='234.0'%20cy='148.4'%20rx='3.8'%20ry='1.3'%20transform='rotate%28185%20234.0%20148.4%29'/%3E%3Cellipse%20cx='230.7'%20cy='151.2'%20rx='1.6'%20ry='0.9'%20transform='rotate%28177%20230.7%20151.2%29'/%3E%3Cellipse%20cx='242.4'%20cy='150.1'%20rx='2.1'%20ry='1.3'%20transform='rotate%28180%20242.4%20150.1%29'/%3E%3Cellipse%20cx='237.9'%20cy='160.1'%20rx='2.2'%20ry='0.9'%20transform='rotate%28145%20237.9%20160.1%29'/%3E%3Cellipse%20cx='236.9'%20cy='142.6'%20rx='2.8'%20ry='1.2'%20transform='rotate%28206%20236.9%20142.6%29'/%3E%3Cellipse%20cx='253.6'%20cy='127.5'%20rx='1.4'%20ry='0.9'%20transform='rotate%28267%20253.6%20127.5%29'/%3E%3C/g%3E%3Cg%20fill='url%28%23g%29'%3E%3Ccircle%20cx='70'%20cy='70'%20r='22'/%3E%3Cellipse%20cx='136.8'%20cy='65.8'%20rx='2.5'%20ry='1.1'%20transform='rotate%28-4%20136.8%2065.8%29'/%3E%3Cellipse%20cx='105.8'%20cy='101.8'%20rx='2.1'%20ry='0.9'%20transform='rotate%2846%20105.8%20101.8%29'/%3E%3Cellipse%20cx='99.5'%20cy='68.3'%20rx='2.6'%20ry='1.6'%20transform='rotate%28-4%2099.5%2068.3%29'/%3E%3Cellipse%20cx='131.4'%20cy='64.2'%20rx='2.4'%20ry='1.6'%20transform='rotate%28-6%20131.4%2064.2%29'/%3E%3Cellipse%20cx='46.5'%20cy='112.1'%20rx='2.9'%20ry='1.7'%20transform='rotate%28115%2046.5%20112.1%29'/%3E%3Cellipse%20cx='93.5'%20cy='79.4'%20rx='3.7'%20ry='2.4'%20transform='rotate%2825%2093.5%2079.4%29'/%3E%3Cellipse%20cx='89.5'%20cy='85.4'%20rx='4.9'%20ry='2.2'%20transform='rotate%2843%2089.5%2085.4%29'/%3E%3Cellipse%20cx='105.2'%20cy='114.7'%20rx='3.3'%20ry='1.3'%20transform='rotate%2856%20105.2%20114.7%29'/%3E%3Cellipse%20cx='114.9'%20cy='61.8'%20rx='3.9'%20ry='1.2'%20transform='rotate%28-12%20114.9%2061.8%29'/%3E%3Cellipse%20cx='127.9'%20cy='103.8'%20rx='4.1'%20ry='1.5'%20transform='rotate%2834%20127.9%20103.8%29'/%3E%3Cellipse%20cx='104.7'%20cy='83.9'%20rx='2.5'%20ry='0.9'%20transform='rotate%2825%20104.7%2083.9%29'/%3E%3Cellipse%20cx='94.7'%20cy='100.3'%20rx='5.7'%20ry='2.7'%20transform='rotate%2855%2094.7%20100.3%29'/%3E%3Cellipse%20cx='68.5'%20cy='91.5'%20rx='4.3'%20ry='1.4'%20transform='rotate%2893%2068.5%2091.5%29'/%3E%3Cellipse%20cx='114.1'%20cy='82.5'%20rx='6.2'%20ry='2.9'%20transform='rotate%2818%20114.1%2082.5%29'/%3E%3Cellipse%20cx='86.5'%20cy='119.4'%20rx='1.4'%20ry='0.9'%20transform='rotate%2874%2086.5%20119.4%29'/%3E%3Cellipse%20cx='93.7'%20cy='97.7'%20rx='8.8'%20ry='3.2'%20transform='rotate%2854%2093.7%2097.7%29'/%3E%3Cellipse%20cx='88.4'%20cy='90.0'%20rx='2.6'%20ry='0.9'%20transform='rotate%2852%2088.4%2090.0%29'/%3E%3Cellipse%20cx='91.2'%20cy='91.8'%20rx='5.1'%20ry='2.3'%20transform='rotate%2850%2091.2%2091.8%29'/%3E%3Cellipse%20cx='88.8'%20cy='91.2'%20rx='4.2'%20ry='2.6'%20transform='rotate%2853%2088.8%2091.2%29'/%3E%3Cellipse%20cx='76.2'%20cy='107.3'%20rx='2.1'%20ry='1.1'%20transform='rotate%2882%2076.2%20107.3%29'/%3E%3Cellipse%20cx='69.8'%20cy='103.2'%20rx='5.4'%20ry='3.0'%20transform='rotate%2890%2069.8%20103.2%29'/%3E%3Cellipse%20cx='109.3'%20cy='84.9'%20rx='7.0'%20ry='2.8'%20transform='rotate%2824%20109.3%2084.9%29'/%3E%3Cellipse%20cx='57.5'%20cy='97.7'%20rx='3.9'%20ry='1.4'%20transform='rotate%28111%2057.5%2097.7%29'/%3E%3Cellipse%20cx='69.8'%20cy='104.1'%20rx='2.1'%20ry='1.4'%20transform='rotate%2890%2069.8%20104.1%29'/%3E%3Cellipse%20cx='82.7'%20cy='98.9'%20rx='4.8'%20ry='2.3'%20transform='rotate%2870%2082.7%2098.9%29'/%3E%3Cellipse%20cx='95.1'%20cy='102.5'%20rx='6.6'%20ry='2.9'%20transform='rotate%2857%2095.1%20102.5%29'/%3E%3Ccircle%20cx='215'%20cy='62'%20r='14'/%3E%3Cellipse%20cx='216.8'%20cy='43.9'%20rx='2.8'%20ry='0.9'%20transform='rotate%28-85%20216.8%2043.9%29'/%3E%3Cellipse%20cx='236.4'%20cy='33.7'%20rx='1.6'%20ry='0.9'%20transform='rotate%28-57%20236.4%2033.7%29'/%3E%3Cellipse%20cx='233.1'%20cy='51.8'%20rx='6.5'%20ry='2.2'%20transform='rotate%28-34%20233.1%2051.8%29'/%3E%3Cellipse%20cx='207.3'%20cy='34.4'%20rx='1.6'%20ry='1.0'%20transform='rotate%28-103%20207.3%2034.4%29'/%3E%3Cellipse%20cx='229.8'%20cy='76.9'%20rx='3.3'%20ry='1.7'%20transform='rotate%2850%20229.8%2076.9%29'/%3E%3Cellipse%20cx='254.2'%20cy='56.6'%20rx='1.9'%20ry='1.0'%20transform='rotate%28-9%20254.2%2056.6%29'/%3E%3Cellipse%20cx='233.0'%20cy='60.4'%20rx='2.7'%20ry='1.1'%20transform='rotate%28-6%20233.0%2060.4%29'/%3E%3Cellipse%20cx='253.9'%20cy='71.6'%20rx='1.8'%20ry='1.0'%20transform='rotate%2816%20253.9%2071.6%29'/%3E%3Cellipse%20cx='231.3'%20cy='59.5'%20rx='2.7'%20ry='1.2'%20transform='rotate%28-10%20231.3%2059.5%29'/%3E%3Cellipse%20cx='228.8'%20cy='52.4'%20rx='2.1'%20ry='1.0'%20transform='rotate%28-39%20228.8%2052.4%29'/%3E%3Cellipse%20cx='234.2'%20cy='46.4'%20rx='5.9'%20ry='1.9'%20transform='rotate%28-44%20234.2%2046.4%29'/%3E%3Cellipse%20cx='243.3'%20cy='44.5'%20rx='3.1'%20ry='1.3'%20transform='rotate%28-36%20243.3%2044.5%29'/%3E%3Cellipse%20cx='230.3'%20cy='56.4'%20rx='6.3'%20ry='2.4'%20transform='rotate%28-23%20230.3%2056.4%29'/%3E%3Cellipse%20cx='255.5'%20cy='48.0'%20rx='2.3'%20ry='0.9'%20transform='rotate%28-22%20255.5%2048.0%29'/%3E%3Cellipse%20cx='219.7'%20cy='40.9'%20rx='3.2'%20ry='2.1'%20transform='rotate%28-79%20219.7%2040.9%29'/%3E%3Cellipse%20cx='244.3'%20cy='51.5'%20rx='4.3'%20ry='1.4'%20transform='rotate%28-23%20244.3%2051.5%29'/%3E%3Cellipse%20cx='247.7'%20cy='44.2'%20rx='2.7'%20ry='1.3'%20transform='rotate%28-33%20247.7%2044.2%29'/%3E%3Cellipse%20cx='222.7'%20cy='32.3'%20rx='4.3'%20ry='1.5'%20transform='rotate%28-78%20222.7%2032.3%29'/%3E%3Cellipse%20cx='224.2'%20cy='28.1'%20rx='2.3'%20ry='0.9'%20transform='rotate%28-77%20224.2%2028.1%29'/%3E%3Ccircle%20cx='335'%20cy='112'%20r='26'/%3E%3Cellipse%20cx='284.8'%20cy='114.5'%20rx='6.0'%20ry='2.4'%20transform='rotate%28177%20284.8%20114.5%29'/%3E%3Cellipse%20cx='253.0'%20cy='101.7'%20rx='5.1'%20ry='1.9'%20transform='rotate%28188%20253.0%20101.7%29'/%3E%3Cellipse%20cx='285.1'%20cy='118.9'%20rx='7.0'%20ry='2.9'%20transform='rotate%28171%20285.1%20118.9%29'/%3E%3Cellipse%20cx='333.2'%20cy='141.2'%20rx='5.2'%20ry='3.6'%20transform='rotate%2893%20333.2%20141.2%29'/%3E%3Cellipse%20cx='273.8'%20cy='120.3'%20rx='3.2'%20ry='1.8'%20transform='rotate%28171%20273.8%20120.3%29'/%3E%3Cellipse%20cx='289.0'%20cy='148.2'%20rx='5.4'%20ry='2.9'%20transform='rotate%28137%20289.0%20148.2%29'/%3E%3Cellipse%20cx='322.6'%20cy='135.7'%20rx='5.0'%20ry='1.9'%20transform='rotate%28114%20322.6%20135.7%29'/%3E%3Cellipse%20cx='264.4'%20cy='140.5'%20rx='3.6'%20ry='1.7'%20transform='rotate%28155%20264.4%20140.5%29'/%3E%3Cellipse%20cx='259.5'%20cy='126.4'%20rx='2.6'%20ry='1.0'%20transform='rotate%28167%20259.5%20126.4%29'/%3E%3Cellipse%20cx='266.7'%20cy='133.6'%20rx='7.2'%20ry='2.4'%20transform='rotate%28160%20266.7%20133.6%29'/%3E%3Cellipse%20cx='284.6'%20cy='111.5'%20rx='4.7'%20ry='2.4'%20transform='rotate%28181%20284.6%20111.5%29'/%3E%3Cellipse%20cx='261.0'%20cy='119.5'%20rx='5.9'%20ry='2.2'%20transform='rotate%28173%20261.0%20119.5%29'/%3E%3Cellipse%20cx='254.6'%20cy='115.8'%20rx='1.5'%20ry='0.9'%20transform='rotate%28177%20254.6%20115.8%29'/%3E%3Cellipse%20cx='311.4'%20cy='140.8'%20rx='5.3'%20ry='2.1'%20transform='rotate%28125%20311.4%20140.8%29'/%3E%3Cellipse%20cx='283.4'%20cy='130.9'%20rx='4.2'%20ry='1.4'%20transform='rotate%28157%20283.4%20130.9%29'/%3E%3Cellipse%20cx='301.2'%20cy='110.3'%20rx='2.7'%20ry='0.9'%20transform='rotate%28183%20301.2%20110.3%29'/%3E%3Cellipse%20cx='308.7'%20cy='127.6'%20rx='8.5'%20ry='3.5'%20transform='rotate%28145%20308.7%20127.6%29'/%3E%3Cellipse%20cx='315.7'%20cy='132.5'%20rx='2.8'%20ry='1.3'%20transform='rotate%28129%20315.7%20132.5%29'/%3E%3Cellipse%20cx='305.9'%20cy='102.5'%20rx='7.3'%20ry='4.0'%20transform='rotate%28201%20305.9%20102.5%29'/%3E%3Cellipse%20cx='277.4'%20cy='134.7'%20rx='4.1'%20ry='1.6'%20transform='rotate%28155%20277.4%20134.7%29'/%3E%3Cellipse%20cx='275.5'%20cy='133.9'%20rx='7.8'%20ry='2.5'%20transform='rotate%28157%20275.5%20133.9%29'/%3E%3Cellipse%20cx='292.3'%20cy='141.8'%20rx='1.5'%20ry='1.1'%20transform='rotate%28141%20292.3%20141.8%29'/%3E%3Cellipse%20cx='299.8'%20cy='148.0'%20rx='4.6'%20ry='2.6'%20transform='rotate%28130%20299.8%20148.0%29'/%3E%3Cellipse%20cx='280.1'%20cy='144.8'%20rx='4.3'%20ry='1.7'%20transform='rotate%28145%20280.1%20144.8%29'/%3E%3Cellipse%20cx='264.9'%20cy='114.4'%20rx='3.8'%20ry='1.3'%20transform='rotate%28178%20264.9%20114.4%29'/%3E%3Cellipse%20cx='260.1'%20cy='135.0'%20rx='2.8'%20ry='1.7'%20transform='rotate%28160%20260.1%20135.0%29'/%3E%3Cellipse%20cx='292.7'%20cy='140.6'%20rx='7.3'%20ry='2.4'%20transform='rotate%28141%20292.7%20140.6%29'/%3E%3Cellipse%20cx='296.9'%20cy='168.7'%20rx='6.2'%20ry='2.0'%20transform='rotate%28120%20296.9%20168.7%29'/%3E%3Cellipse%20cx='280.4'%20cy='114.0'%20rx='4.4'%20ry='2.5'%20transform='rotate%28178%20280.4%20114.0%29'/%3E%3Cellipse%20cx='286.8'%20cy='147.9'%20rx='4.1'%20ry='2.3'%20transform='rotate%28139%20286.8%20147.9%29'/%3E%3Ccircle%20cx='150'%20cy='145'%20r='11'/%3E%3Cellipse%20cx='173.0'%20cy='124.9'%20rx='3.1'%20ry='1.0'%20transform='rotate%28-46%20173.0%20124.9%29'/%3E%3Cellipse%20cx='164.6'%20cy='133.5'%20rx='4.6'%20ry='1.6'%20transform='rotate%28-43%20164.6%20133.5%29'/%3E%3Cellipse%20cx='170.5'%20cy='144.6'%20rx='2.0'%20ry='0.9'%20transform='rotate%28-1%20170.5%20144.6%29'/%3E%3Cellipse%20cx='168.2'%20cy='132.1'%20rx='2.6'%20ry='0.9'%20transform='rotate%28-40%20168.2%20132.1%29'/%3E%3Cellipse%20cx='164.0'%20cy='143.9'%20rx='2.9'%20ry='1.7'%20transform='rotate%28-5%20164.0%20143.9%29'/%3E%3Cellipse%20cx='165.1'%20cy='141.1'%20rx='2.1'%20ry='0.9'%20transform='rotate%28-17%20165.1%20141.1%29'/%3E%3Cellipse%20cx='164.8'%20cy='166.2'%20rx='2.8'%20ry='1.1'%20transform='rotate%2859%20164.8%20166.2%29'/%3E%3Cellipse%20cx='173.6'%20cy='165.8'%20rx='1.6'%20ry='0.9'%20transform='rotate%2846%20173.6%20165.8%29'/%3E%3Cellipse%20cx='174.5'%20cy='144.7'%20rx='2.4'%20ry='0.9'%20transform='rotate%28-1%20174.5%20144.7%29'/%3E%3Cellipse%20cx='180.8'%20cy='138.9'%20rx='1.8'%20ry='0.9'%20transform='rotate%28-13%20180.8%20138.9%29'/%3E%3Cellipse%20cx='170.2'%20cy='139.4'%20rx='4.3'%20ry='1.4'%20transform='rotate%28-18%20170.2%20139.4%29'/%3E%3Cellipse%20cx='180.6'%20cy='158.5'%20rx='2.2'%20ry='0.9'%20transform='rotate%2827%20180.6%20158.5%29'/%3E%3Cellipse%20cx='155.6'%20cy='158.8'%20rx='2.9'%20ry='1.3'%20transform='rotate%2871%20155.6%20158.8%29'/%3E%3Cellipse%20cx='184.3'%20cy='147.8'%20rx='1.9'%20ry='0.9'%20transform='rotate%286%20184.3%20147.8%29'/%3E%3Cellipse%20cx='180.5'%20cy='148.1'%20rx='2.1'%20ry='0.9'%20transform='rotate%287%20180.5%20148.1%29'/%3E%3Cellipse%20cx='174.6'%20cy='147.7'%20rx='2.8'%20ry='0.9'%20transform='rotate%287%20174.6%20147.7%29'/%3E%3Ccircle%20cx='285'%20cy='34'%20r='8'/%3E%3Cellipse%20cx='297.9'%20cy='51.5'%20rx='2.0'%20ry='0.9'%20transform='rotate%2858%20297.9%2051.5%29'/%3E%3Cellipse%20cx='284.1'%20cy='53.2'%20rx='2.0'%20ry='0.9'%20transform='rotate%2892%20284.1%2053.2%29'/%3E%3Cellipse%20cx='284.3'%20cy='46.2'%20rx='2.3'%20ry='0.9'%20transform='rotate%2893%20284.3%2046.2%29'/%3E%3Cellipse%20cx='287.5'%20cy='52.6'%20rx='1.6'%20ry='0.9'%20transform='rotate%2884%20287.5%2052.6%29'/%3E%3Cellipse%20cx='291.2'%20cy='43.6'%20rx='2.1'%20ry='1.1'%20transform='rotate%2861%20291.2%2043.6%29'/%3E%3Cellipse%20cx='293.1'%20cy='40.2'%20rx='1.9'%20ry='1.2'%20transform='rotate%2842%20293.1%2040.2%29'/%3E%3Cellipse%20cx='281.0'%20cy='48.5'%20rx='1.6'%20ry='0.9'%20transform='rotate%28103%20281.0%2048.5%29'/%3E%3Cellipse%20cx='297.5'%20cy='41.6'%20rx='2.1'%20ry='0.9'%20transform='rotate%2836%20297.5%2041.6%29'/%3E%3Cellipse%20cx='290.5'%20cy='42.9'%20rx='2.3'%20ry='0.9'%20transform='rotate%2862%20290.5%2042.9%29'/%3E%3Cellipse%20cx='301.7'%20cy='47.6'%20rx='2.6'%20ry='0.9'%20transform='rotate%2844%20301.7%2047.6%29'/%3E%3Cellipse%20cx='295.1'%20cy='41.0'%20rx='3.2'%20ry='1.1'%20transform='rotate%2839%20295.1%2041.0%29'/%3E%3Cellipse%20cx='284.7'%20cy='46.2'%20rx='2.1'%20ry='1.2'%20transform='rotate%2891%20284.7%2046.2%29'/%3E%3Cellipse%20cx='300.4'%20cy='51.4'%20rx='1.5'%20ry='0.9'%20transform='rotate%2853%20300.4%2051.4%29'/%3E%3Cellipse%20cx='289.1'%20cy='44.9'%20rx='2.6'%20ry='0.9'%20transform='rotate%2872%20289.1%2044.9%29'/%3E%3Ccircle%20cx='32'%20cy='150'%20r='9'/%3E%3Cellipse%20cx='47.1'%20cy='158.5'%20rx='1.8'%20ry='1.1'%20transform='rotate%2833%2047.1%20158.5%29'/%3E%3Cellipse%20cx='37.9'%20cy='142.4'%20rx='2.4'%20ry='0.9'%20transform='rotate%28-56%2037.9%20142.4%29'/%3E%3Cellipse%20cx='58.7'%20cy='154.1'%20rx='1.4'%20ry='0.9'%20transform='rotate%2810%2058.7%20154.1%29'/%3E%3Cellipse%20cx='38.6'%20cy='134.3'%20rx='1.7'%20ry='1.0'%20transform='rotate%28-70%2038.6%20134.3%29'/%3E%3Cellipse%20cx='43.0'%20cy='146.8'%20rx='1.3'%20ry='0.9'%20transform='rotate%28-19%2043.0%20146.8%29'/%3E%3Cellipse%20cx='44.5'%20cy='135.8'%20rx='1.6'%20ry='0.9'%20transform='rotate%28-53%2044.5%20135.8%29'/%3E%3Cellipse%20cx='44.3'%20cy='144.1'%20rx='4.2'%20ry='1.3'%20transform='rotate%28-29%2044.3%20144.1%29'/%3E%3Cellipse%20cx='43.5'%20cy='149.2'%20rx='3.4'%20ry='1.5'%20transform='rotate%28-5%2043.5%20149.2%29'/%3E%3Cellipse%20cx='54.4'%20cy='141.7'%20rx='2.0'%20ry='0.9'%20transform='rotate%28-23%2054.4%20141.7%29'/%3E%3Cellipse%20cx='45.6'%20cy='135.9'%20rx='2.4'%20ry='0.9'%20transform='rotate%28-50%2045.6%20135.9%29'/%3E%3Cellipse%20cx='56.3'%20cy='142.3'%20rx='2.0'%20ry='0.9'%20transform='rotate%28-20%2056.3%20142.3%29'/%3E%3Cellipse%20cx='45.2'%20cy='146.1'%20rx='2.1'%20ry='0.9'%20transform='rotate%28-19%2045.2%20146.1%29'/%3E%3Cellipse%20cx='38.9'%20cy='143.2'%20rx='4.4'%20ry='1.5'%20transform='rotate%28-49%2038.9%20143.2%29'/%3E%3Cellipse%20cx='50.0'%20cy='139.4'%20rx='2.2'%20ry='0.9'%20transform='rotate%28-35%2050.0%20139.4%29'/%3E%3Cellipse%20cx='36.3'%20cy='133.7'%20rx='3.3'%20ry='1.2'%20transform='rotate%28-77%2036.3%20133.7%29'/%3E%3Ccircle%20cx='382'%20cy='42'%20r='7'/%3E%3Cellipse%20cx='375.3'%20cy='56.9'%20rx='2.6'%20ry='0.9'%20transform='rotate%28111%20375.3%2056.9%29'/%3E%3Cellipse%20cx='368.2'%20cy='41.2'%20rx='2.8'%20ry='0.9'%20transform='rotate%28184%20368.2%2041.2%29'/%3E%3Cellipse%20cx='379.9'%20cy='58.1'%20rx='2.4'%20ry='0.9'%20transform='rotate%2896%20379.9%2058.1%29'/%3E%3Cellipse%20cx='386.0'%20cy='48.9'%20rx='2.0'%20ry='0.9'%20transform='rotate%2864%20386.0%2048.9%29'/%3E%3Cellipse%20cx='368.1'%20cy='50.6'%20rx='1.6'%20ry='0.9'%20transform='rotate%28144%20368.1%2050.6%29'/%3E%3Cellipse%20cx='372.3'%20cy='58.4'%20rx='1.8'%20ry='0.9'%20transform='rotate%28117%20372.3%2058.4%29'/%3E%3Cellipse%20cx='381.3'%20cy='55.3'%20rx='2.9'%20ry='0.9'%20transform='rotate%2893%20381.3%2055.3%29'/%3E%3Cellipse%20cx='385.0'%20cy='56.5'%20rx='2.5'%20ry='0.9'%20transform='rotate%2880%20385.0%2056.5%29'/%3E%3Cellipse%20cx='373.2'%20cy='54.3'%20rx='1.7'%20ry='0.9'%20transform='rotate%28121%20373.2%2054.3%29'/%3E%3Cellipse%20cx='376.4'%20cy='52.7'%20rx='1.6'%20ry='0.9'%20transform='rotate%28114%20376.4%2052.7%29'/%3E%3Cellipse%20cx='379.1'%20cy='51.6'%20rx='2.5'%20ry='1.1'%20transform='rotate%28104%20379.1%2051.6%29'/%3E%3Cellipse%20cx='373.3'%20cy='52.7'%20rx='2.2'%20ry='0.9'%20transform='rotate%28125%20373.3%2052.7%29'/%3E%3Cellipse%20cx='363.6'%20cy='47.9'%20rx='2.2'%20ry='0.9'%20transform='rotate%28159%20363.6%2047.9%29'/%3E%3Ccircle%20cx='255'%20cy='150'%20r='10'/%3E%3Cellipse%20cx='228.2'%20cy='146.9'%20rx='2.8'%20ry='0.9'%20transform='rotate%28188%20228.2%20146.9%29'/%3E%3Cellipse%20cx='241.8'%20cy='144.0'%20rx='2.9'%20ry='1.2'%20transform='rotate%28208%20241.8%20144.0%29'/%3E%3Cellipse%20cx='245.1'%20cy='143.2'%20rx='3.7'%20ry='1.7'%20transform='rotate%28219%20245.1%20143.2%29'/%3E%3Cellipse%20cx='239.0'%20cy='158.8'%20rx='2.3'%20ry='0.9'%20transform='rotate%28147%20239.0%20158.8%29'/%3E%3Cellipse%20cx='232.0'%20cy='149.3'%20rx='2.4'%20ry='0.9'%20transform='rotate%28182%20232.0%20149.3%29'/%3E%3Cellipse%20cx='238.6'%20cy='148.2'%20rx='1.5'%20ry='0.9'%20transform='rotate%28188%20238.6%20148.2%29'/%3E%3Cellipse%20cx='228.8'%20cy='144.4'%20rx='2.7'%20ry='0.9'%20transform='rotate%28194%20228.8%20144.4%29'/%3E%3Cellipse%20cx='223.6'%20cy='145.8'%20rx='1.4'%20ry='0.9'%20transform='rotate%28189%20223.6%20145.8%29'/%3E%3Cellipse%20cx='224.9'%20cy='150.5'%20rx='2.0'%20ry='0.9'%20transform='rotate%28179%20224.9%20150.5%29'/%3E%3Cellipse%20cx='236.2'%20cy='139.9'%20rx='3.3'%20ry='1.2'%20transform='rotate%28212%20236.2%20139.9%29'/%3E%3Cellipse%20cx='234.0'%20cy='148.4'%20rx='3.8'%20ry='1.3'%20transform='rotate%28185%20234.0%20148.4%29'/%3E%3Cellipse%20cx='230.7'%20cy='151.2'%20rx='1.6'%20ry='0.9'%20transform='rotate%28177%20230.7%20151.2%29'/%3E%3Cellipse%20cx='242.4'%20cy='150.1'%20rx='2.1'%20ry='1.3'%20transform='rotate%28180%20242.4%20150.1%29'/%3E%3Cellipse%20cx='237.9'%20cy='160.1'%20rx='2.2'%20ry='0.9'%20transform='rotate%28145%20237.9%20160.1%29'/%3E%3Cellipse%20cx='236.9'%20cy='142.6'%20rx='2.8'%20ry='1.2'%20transform='rotate%28206%20236.9%20142.6%29'/%3E%3Cellipse%20cx='253.6'%20cy='127.5'%20rx='1.4'%20ry='0.9'%20transform='rotate%28267%20253.6%20127.5%29'/%3E%3Ccircle%20cx='357'%20cy='157'%20r='1.5'/%3E%3Ccircle%20cx='144'%20cy='54'%20r='1.6'/%3E%3Ccircle%20cx='226'%20cy='118'%20r='1.5'/%3E%3Ccircle%20cx='301'%20cy='38'%20r='0.9'/%3E%3Ccircle%20cx='392'%20cy='183'%20r='1.8'/%3E%3Ccircle%20cx='16'%20cy='12'%20r='1.0'/%3E%3Ccircle%20cx='170'%20cy='125'%20r='0.7'/%3E%3Ccircle%20cx='217'%20cy='14'%20r='0.7'/%3E%3Ccircle%20cx='271'%20cy='110'%20r='1.5'/%3E%3Ccircle%20cx='149'%20cy='96'%20r='0.9'/%3E%3Ccircle%20cx='137'%20cy='149'%20r='1.8'/%3E%3Ccircle%20cx='30'%20cy='24'%20r='1.7'/%3E%3Ccircle%20cx='249'%20cy='154'%20r='0.9'/%3E%3Ccircle%20cx='170'%20cy='52'%20r='1.7'/%3E%3Ccircle%20cx='148'%20cy='131'%20r='2.0'/%3E%3Ccircle%20cx='130'%20cy='110'%20r='1.6'/%3E%3Ccircle%20cx='368'%20cy='86'%20r='1.1'/%3E%3Ccircle%20cx='39'%20cy='175'%20r='0.7'/%3E%3Ccircle%20cx='33'%20cy='113'%20r='1.3'/%3E%3Ccircle%20cx='274'%20cy='60'%20r='1.7'/%3E%3Ccircle%20cx='30'%20cy='43'%20r='1.5'/%3E%3Ccircle%20cx='33'%20cy='61'%20r='1.6'/%3E%3Ccircle%20cx='278'%20cy='57'%20r='0.8'/%3E%3Ccircle%20cx='143'%20cy='145'%20r='1.1'/%3E%3Ccircle%20cx='47'%20cy='142'%20r='1.4'/%3E%3Ccircle%20cx='367'%20cy='188'%20r='1.9'/%3E%3Ccircle%20cx='175'%20cy='161'%20r='1.0'/%3E%3Ccircle%20cx='127'%20cy='80'%20r='1.9'/%3E%3Ccircle%20cx='358'%20cy='50'%20r='1.1'/%3E%3Ccircle%20cx='146'%20cy='73'%20r='1.2'/%3E%3Ccircle%20cx='155'%20cy='39'%20r='1.4'/%3E%3Ccircle%20cx='319'%20cy='108'%20r='1.8'/%3E%3Ccircle%20cx='225'%20cy='35'%20r='1.7'/%3E%3Ccircle%20cx='352'%20cy='56'%20r='0.6'/%3E%3Ccircle%20cx='206'%20cy='109'%20r='1.4'/%3E%3Ccircle%20cx='387'%20cy='130'%20r='1.7'/%3E%3Ccircle%20cx='26'%20cy='109'%20r='1.7'/%3E%3Ccircle%20cx='34'%20cy='16'%20r='1.6'/%3E%3Ccircle%20cx='360'%20cy='17'%20r='1.5'/%3E%3Ccircle%20cx='58'%20cy='149'%20r='1.5'/%3E%3Ccircle%20cx='98'%20cy='44'%20r='1.7'/%3E%3Ccircle%20cx='209'%20cy='153'%20r='1.2'/%3E%3Ccircle%20cx='135'%20cy='194'%20r='1.5'/%3E%3Ccircle%20cx='197'%20cy='107'%20r='1.6'/%3E%3Ccircle%20cx='283'%20cy='183'%20r='1.2'/%3E%3Ccircle%20cx='330'%20cy='133'%20r='1.8'/%3E%3Ccircle%20cx='322'%20cy='167'%20r='1.8'/%3E%3Ccircle%20cx='383'%20cy='128'%20r='1.3'/%3E%3Ccircle%20cx='284'%20cy='160'%20r='1.2'/%3E%3Ccircle%20cx='168'%20cy='29'%20r='1.6'/%3E%3Ccircle%20cx='396'%20cy='75'%20r='0.8'/%3E%3Ccircle%20cx='82'%20cy='85'%20r='1.0'/%3E%3Ccircle%20cx='388'%20cy='12'%20r='1.0'/%3E%3Ccircle%20cx='46'%20cy='130'%20r='1.7'/%3E%3Ccircle%20cx='72'%20cy='12'%20r='1.2'/%3E%3Ccircle%20cx='234'%20cy='182'%20r='0.7'/%3E%3Ccircle%20cx='43'%20cy='37'%20r='0.9'/%3E%3Ccircle%20cx='94'%20cy='143'%20r='1.4'/%3E%3Ccircle%20cx='90'%20cy='37'%20r='1.0'/%3E%3Ccircle%20cx='69'%20cy='152'%20r='1.0'/%3E%3Ccircle%20cx='219'%20cy='163'%20r='1.3'/%3E%3Ccircle%20cx='104'%20cy='177'%20r='1.9'/%3E%3Ccircle%20cx='137'%20cy='109'%20r='1.9'/%3E%3Ccircle%20cx='193'%20cy='44'%20r='0.7'/%3E%3Ccircle%20cx='379'%20cy='160'%20r='1.1'/%3E%3Ccircle%20cx='211'%20cy='103'%20r='1.0'/%3E%3Ccircle%20cx='396'%20cy='132'%20r='0.9'/%3E%3Ccircle%20cx='4'%20cy='95'%20r='1.1'/%3E%3Ccircle%20cx='319'%20cy='143'%20r='1.4'/%3E%3Ccircle%20cx='63'%20cy='31'%20r='1.1'/%3E%3C/g%3E%3C/g%3E%3Cg%20fill='%23ff8a8a'%20opacity='.45'%20filter='url%28%23b%29'%3E%3Cellipse%20cx='63'%20cy='62'%20rx='6.2'%20ry='3.1'%20transform='rotate%28-30%2063%2062%29'/%3E%3Cellipse%20cx='211'%20cy='57'%20rx='3.9'%20ry='2.0'%20transform='rotate%28-30%20211%2057%29'/%3E%3Cellipse%20cx='327'%20cy='103'%20rx='7.3'%20ry='3.6'%20transform='rotate%28-30%20327%20103%29'/%3E%3Cellipse%20cx='147'%20cy='141'%20rx='3.1'%20ry='1.5'%20transform='rotate%28-30%20147%20141%29'/%3E%3Cellipse%20cx='283'%20cy='31'%20rx='2.2'%20ry='1.1'%20transform='rotate%28-30%20283%2031%29'/%3E%3Cellipse%20cx='29'%20cy='147'%20rx='2.5'%20ry='1.3'%20transform='rotate%28-30%2029%20147%29'/%3E%3Cellipse%20cx='380'%20cy='40'%20rx='2.0'%20ry='1.0'%20transform='rotate%28-30%20380%2040%29'/%3E%3Cellipse%20cx='252'%20cy='146'%20rx='2.8'%20ry='1.4'%20transform='rotate%28-30%20252%20146%29'/%3E%3C/g%3E%3C/svg%3E");
  background-size: 100% 100%; background-repeat: no-repeat;
  -webkit-background-clip: text; background-clip: text;
  -webkit-text-fill-color: transparent; color: transparent;
}
.hero h1 .blood.flip { background-position: 100% 0; transform: none; }
.hero .sub { margin: 18px 0 0; font: 700 clamp(1.3rem, 4.5vw, 2.1rem)/1 var(--display); letter-spacing: .24em; text-transform: uppercase; color: var(--muted); }
.hero p.lede { max-width: 56ch; margin: 28px 0 0; font-size: 1.1rem; color: #cfc8c8; }
.cta { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 32px; }
.btn { display: inline-flex; align-items: center; min-height: 48px; padding: 0 26px; border-radius: 4px; font: 600 .95rem/1 var(--body); letter-spacing: .06em; text-transform: uppercase; text-decoration: none; border: 1px solid var(--line); background: var(--panel); transition: background .15s, border-color .15s; }
.btn:hover { background: var(--panel-hot); border-color: var(--accent); }
.btn.primary { background: var(--red); border-color: var(--red-hot); }
.btn.primary:hover { background: var(--red-hot); }

section { padding-block: 56px; border-top: 1px solid var(--line); }
h2 { margin: 0 0 8px; font: 800 clamp(1.9rem, 6vw, 2.8rem)/1 var(--display); text-transform: uppercase; letter-spacing: .02em; }
h2 + p { margin: 0 0 28px; max-width: 58ch; color: var(--muted); }

.roster { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 8px; }
.roster li { min-width: 0; }
.roster a { display: flex; flex-direction: column; gap: 6px; height: 100%; padding: 16px 16px 14px; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; text-decoration: none; transition: border-color .15s, background .15s; }
.roster a:hover { background: var(--panel-hot); border-color: var(--red-hot); }
.roster .nm { font: 700 1.25rem/1.1 var(--display); letter-spacing: .06em; text-transform: uppercase; overflow-wrap: anywhere; }
.tag { font: 600 .68rem/1 var(--body); letter-spacing: .12em; text-transform: uppercase; }
.tag.executioner { color: var(--role-executioner); }
.tag.pursuer { color: var(--role-pursuer); }
.tag.anomaly { color: var(--role-anomaly); }
.tag.diff { color: var(--star); letter-spacing: .18em; font-size: .8rem; }
.tag.hider { color: var(--stat); }
.k.hk { grid-template-columns: minmax(0, 1fr); max-width: 720px; }

.steps { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; counter-reset: step; }
.steps li { counter-increment: step; display: grid; grid-template-columns: 56px 1fr; gap: 16px; align-items: start; padding: 20px; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; }
.steps li::before { content: counter(step); font: 900 2.6rem/.9 var(--display); color: var(--accent); }
.steps b { display: block; margin-bottom: 2px; font: 700 1.3rem/1.15 var(--display); letter-spacing: .05em; text-transform: uppercase; }
.steps span { color: var(--muted); }
.note { margin: 20px 0 0; font-size: .9rem; color: var(--muted); max-width: 64ch; }
.pagehead { padding-block: 40px 8px; }
.pagehead h1 { margin: 0 0 12px; font: 900 clamp(2.6rem, 9vw, 5rem)/.9 var(--display); text-transform: uppercase; letter-spacing: -.01em; }
.pagehead p { margin: 0; max-width: 60ch; color: #cfc8c8; font-size: 1.05rem; }
.backlink { display: inline-block; margin-top: 8px; font-size: .9rem; color: var(--muted); text-decoration: none; border-bottom: 1px solid var(--line); padding-bottom: 1px; }
.backlink:hover { color: var(--text); border-color: var(--accent); }
.whylink { margin: 14px 0 0; font-size: .9rem; color: var(--muted); }
.whylink a { color: var(--text); text-decoration: none; border-bottom: 1px solid var(--line); padding-bottom: 1px; }
.whylink a:hover { border-color: var(--accent); }
.why { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
.why li { padding: 16px 20px; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; color: var(--muted); }
.why b { display: block; margin-bottom: 2px; font: 700 1.2rem/1.15 var(--display); letter-spacing: .05em; text-transform: uppercase; color: var(--text); }

footer { padding-block: 32px 48px; border-top: 1px solid var(--line); color: var(--muted); font-size: .85rem; }
footer p { margin: 0; max-width: 70ch; }

/* killer page */
.crumb { display: inline-block; margin-bottom: 20px; font-size: .9rem; color: var(--muted); text-decoration: none; border-bottom: 1px solid var(--line); padding-bottom: 2px; }
.crumb:hover { color: var(--text); border-color: var(--accent); }
.k { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); gap: 32px; padding-block: 40px 56px; border-top: 1px solid var(--line); align-items: start; }
.stage { position: sticky; top: 16px; aspect-ratio: 1 / 1; background: var(--bg); border: 1px solid var(--line); border-radius: 4px; overflow: hidden; display: grid; place-items: center;
  background-image: radial-gradient(ellipse at 50% 85%, #3a1212 0%, #1a1212 45%, #120f0f 75%); }
.stage .initial { font: 900 clamp(8rem, 28vw, 15rem)/1 var(--display); color: var(--panel-hot); user-select: none; }
.stage video { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.stage video[hidden] { display: none; }
.k h1 { margin: 0; font: 900 clamp(2.6rem, 9vw, 4.6rem)/.92 var(--display); text-transform: uppercase; letter-spacing: .01em; overflow-wrap: anywhere; }
.meta { display: flex; flex-wrap: wrap; align-items: center; gap: 14px; margin-top: 12px; }
.stars { font-size: 1.15rem; letter-spacing: .12em; color: var(--star-off); }
.stars b { font-weight: 400; color: var(--star); }
.stars small { margin-left: 6px; font: 600 .68rem/1 var(--body); letter-spacing: .12em; text-transform: uppercase; color: var(--muted); }
.tagline { margin: 22px 0 0; font: 700 clamp(1.3rem, 4vw, 1.8rem)/1.15 var(--display); letter-spacing: .04em; text-transform: uppercase; color: #cfc8c8; }
.stats { display: flex; flex-wrap: wrap; gap: 8px; margin: 24px 0 0; padding: 0; list-style: none; }
.stats li { padding: 10px 16px; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; }
.stats span { display: block; font: 600 .66rem/1 var(--body); letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.stats b { display: block; margin-top: 4px; font: 800 1.5rem/1 var(--display); letter-spacing: .04em; color: var(--stat); }
.k h2.abil { margin: 36px 0 12px; font-size: 1.6rem; }
.abilities { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
.abilities li { padding: 16px 18px; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; }
.abilities .an { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; font: 700 1.3rem/1.1 var(--display); letter-spacing: .05em; text-transform: uppercase; color: var(--ability); }
.key { font: 600 .68rem/1 var(--body); letter-spacing: .1em; padding: 5px 8px; border: 1px solid var(--line); border-radius: 3px; background: var(--bg); color: var(--text); }
.key.passive { color: var(--muted); }
.abilities p { margin: 6px 0 0; color: #cfc8c8; }
.over { margin: 36px 0 0; max-width: 60ch; color: var(--muted); }
.over p { margin: 0 0 12px; }
.pager { display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; padding-block: 28px 8px; border-top: 1px solid var(--line); }
.pager a { display: flex; flex-direction: column; gap: 4px; min-width: 0; text-decoration: none; padding: 14px 18px; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; transition: border-color .15s, background .15s; }
.pager a:hover { background: var(--panel-hot); border-color: var(--red-hot); }
.pager small { font: 600 .66rem/1 var(--body); letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.pager b { font: 700 1.2rem/1.1 var(--display); letter-spacing: .06em; text-transform: uppercase; }
.pager .next { text-align: right; margin-left: auto; }

@media (max-width: 760px) {
  .k { grid-template-columns: minmax(0, 1fr); gap: 24px; }
  .stage { position: relative; top: 0; aspect-ratio: 1 / 1; }
}
@media (max-width: 520px) {
  .steps li { grid-template-columns: 40px 1fr; padding: 16px; }
  .btn { width: 100%; justify-content: center; }
  .roster { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .roster a { padding: 14px 12px; }
  .roster .nm { font-size: 1.05rem; }
  .pager a { width: 100%; }
  .pager .next { text-align: left; }
}
/* patch notes */
.top nav { display: flex; align-items: center; gap: 22px; }
.jump { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 20px; }
.jump a { padding: 8px 14px; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; font: 700 1rem/1 var(--display); letter-spacing: .08em; text-decoration: none; transition: border-color .15s, background .15s; }
.jump a:hover { background: var(--panel-hot); border-color: var(--red-hot); }
.releases { display: grid; gap: 16px; }
.release { padding: 32px 32px 36px; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; scroll-margin-top: 16px; }
.release h2 { margin: 0; font: 800 clamp(1.9rem, 6vw, 3rem)/1 var(--display); text-transform: uppercase; letter-spacing: .02em; }
.release .ver { color: var(--accent); }
.release .kind { margin: 8px 0 0; font: 600 .72rem/1 var(--body); letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.release .lead { margin: 18px 0 0; max-width: 62ch; font-size: 1.05rem; color: #cfc8c8; }
.grp { padding: 0; border-top: 1px solid var(--line); margin-top: 32px; padding-top: 28px; }
.grp h3 { margin: 0; font: 800 1.7rem/1.05 var(--display); letter-spacing: .04em; text-transform: uppercase; color: var(--ability); }
.gintro { margin: 8px 0 0; max-width: 62ch; color: #cfc8c8; }
.subs { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 380px), 1fr)); gap: 10px; margin-top: 16px; }
.psub { padding: 16px 18px 14px; background: var(--bg); border: 1px solid var(--line); border-radius: 4px; }
.psub h4 { margin: 0 0 6px; font: 700 1.25rem/1.1 var(--display); letter-spacing: .06em; text-transform: uppercase; }
.psub p { margin: 0 0 8px; color: var(--muted); }
.psub ul { margin: 0; padding: 0; list-style: none; display: grid; gap: 6px; }
.psub li { position: relative; padding-left: 16px; color: #cfc8c8; }
.psub strong { color: var(--text); }
.psub li::before { content: ""; position: absolute; left: 0; top: .62em; width: 6px; height: 6px; background: var(--accent); border-radius: 1px; }
.release > .grp:first-child { margin-top: 0; padding-top: 0; border-top: 0; }
.release .warn { margin-top: 32px; padding: 14px 16px; border-left: 3px solid var(--accent); background: var(--bg); }
.release .warn b { display: block; margin-bottom: 2px; font: 700 1.1rem/1.1 var(--display); letter-spacing: .05em; text-transform: uppercase; }
.release .warn p { margin: 0; max-width: 62ch; color: #cfc8c8; }
.release .thanks { margin: 24px 0 0; font-weight: 600; }
@media (max-width: 520px) { .top .howlink { margin-left: 0; } .release { padding: 22px 16px 26px; } .top nav { gap: 14px; } .psub { padding: 14px 14px 12px; } }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; scroll-behavior: auto !important; } }
"""


def head(title, desc, css, root, canonical_path=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#120f0f">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&family=Inter:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{root}site.css">
</head>
<body>
<div class="wrap">
  <header class="top">
    <a class="mark" href="{root}index.html">Fight or Flight <span>:</span> Hide N Seek</a>
    <a class="link howlink" href="{root}how-to-play.html">How to play</a>
    <nav>
      <a class="link" href="{root}patch-notes.html">Patch notes</a>
      <a class="link" href="{DISCORD}" target="_blank" rel="noopener">Discord</a>
    </nav>
  </header>
"""


def foot():
    return """
  <footer>
    <p>Fight or Flight : Hide N Seek is a fan-made gamemode for Garry's Mod. Killer names belong to their respective owners and are used here only to describe the content.</p>
  </footer>
</div>
</body>
</html>
"""


def role_tag(role):
    return f'<span class="tag {esc(role.lower())}">{esc(role)}</span>' if role else ""


# Newest first. A release has groups; a group has an optional intro and subsections; a subsection has
# an optional name, optional text and a list of items. `code` in text becomes <code>.
PATCHES = [
    {
        "version": "v0.3.0 Beta",
        "kind": "Major Beta Update and Overhaul",
        "groups": [
            {"title": "New content", "subs": [
                {"name": "New killers", "items": [
                    "Stalker",
                    "Agatha",
                    "Hellborn",
                ]},
                {"name": "New mechanic: Generator Maps", "items": [
                    "On maps with generators, the round timer pauses 2 minutes after the grace period ends.",
                    "Hold E to repair a generator. It takes 30 seconds, and up to 3 players can work on one at once, each adding the same speed.",
                    "Turn on 2 generators to resume the timer. Repaired generators stay repaired.",
                    "Generators glow and a banner shows while the timer is paused.",
                    "Killers can punch a generator to take away 10% of its progress and stop it from being worked on for 8 seconds.",
                ]},
                {"name": "New mechanic: Wall Pogo", "items": [
                    "Press SPACE in mid-air near a wall to launch off it in the direction you are looking. Looking up goes high, looking down shoots you down.",
                    "Ready again when you land, or after 4 seconds.",
                ]},
                {"name": "New mechanic: Hider Shove (V)", "items": [
                    "Shove killers and other players in front of you with any weapon equipped.",
                    "Small damage and a knockback. It also breaks vents, glass and props.",
                ]},
                {"name": "New mechanic: Headshots", "text": "Certain weapons can now headshot killers and ghosts for greater damage and effects. Aim for the head.", "items": [
                    "A headshot plays a headshot sound that only the shooter hears.",
                    "Deagle: a headshot does 1.3x damage.",
                    "AWP: a headshot does 1.5x damage.",
                    "Hunting Bow: a headshot does 1.5x damage and knocks the killer back 1.3x as far.",
                    "Every killer has a head zone that follows the head through every animation, so shots aimed at the head count as headshots.",
                    "The Minigun and the Boxing Gloves can't headshot.",
                ]},
                {"name": "New hider class: Juggernaut", "items": [
                    "Spawns with the Minigun and RPG.",
                    "Iron Will (passive): survives the first hit that would down him.",
                ]},
                {"name": "Killer menu role tags", "items": [
                    "Killers are now tagged Anomaly, Executioner or Pursuer.",
                ]},
            ]},
            {"title": "Killer changes & balance", "subs": [
                {"name": "Executioners reworked", "text": "**Executioners are no longer slow one-shotters.** They have been reworked from the ground up.", "items": [
                    "**Executioners no longer down hiders in one hit.** Their primary is now a plain 35-damage hit, and only the hit that would down the hider plays the kill sequence.",
                    "**Executioners are no longer slow.** Every Executioner runs 80 faster than before.",
                    "Their lunge is now the big hit: 3.5x a normal hit, and it always downs. A missed lunge costs double cooldown.",
                    "Lunge speed is 1.2x for Executioners and 1.4x for Pursuers.",
                ]},
                {"name": "Executioner run speeds", "items": [
                    "Slenderman 420 to 500",
                    "Locust 472 to 552",
                    "Obelisk sprint 980 to 1060 (walk 350 to 430, run 200 to 280)",
                    "The Omnidroid 490 to 570",
                    "Warden 475 to 555",
                    "Doodlebob 495 to 575",
                    "Hello Neighbor 485 to 565",
                    "W.Y.S.T 490 to 570",
                    "Nosey 420 to 500",
                    "Redrawn Bend-O-Tron 500 to 580",
                ]},
                {"name": "Herobrine", "items": [
                    "TNT (G) now slows hiders within 350 units to 50% speed.",
                    "Spectral Sight (RMB) cooldown is 35s.",
                ]},
                {"name": "Huntsman Spider", "items": [
                    "Camouflage reworked: no more ceiling latch, silent while cloaked, no lunge, and no full speed after a bite.",
                    "Hiders can see him while cloaked from 450 units away.",
                    "Cloaked hits and backstabs now have their own sounds.",
                    "Web Trap cooldown 10s to 40s.",
                    "Hiders can now break webs by holding E for 3.5s.",
                    "Breaking free of a web takes 20 presses of E.",
                ]},
                {"name": "Redrawn Bendy", "items": [
                    "Can now be stunned by gunfire.",
                    "His trap can be broken by holding E for 3s, and no longer disappears on its own.",
                ]},
                {"name": "Phantom Foxy", "items": [
                    "Blur Dash (T) no longer gets stuck going uphill.",
                    "Pounce (R) now has a 1s wind-up: he turns red, a charge sound plays and he slows down.",
                    "The pounce catch window is 1s longer.",
                ]},
                {"name": "Phantom Bonnie", "items": [
                    "Flight is much easier to control. He reaches full speed instantly and stops quickly when you let go.",
                ]},
                {"name": "Plushtrap", "items": [
                    "Plush Pounce is more forgiving, with a bigger touch range.",
                    "Hide then Seek: stealth after a landed pounce is 1s (was 5s).",
                    "His pounce no longer hits spectators or phasing hiders.",
                ]},
                {"name": "Warden", "items": [
                    "Sonic Boom (SPACE): twice the range, stopped by walls, and can't be used underground.",
                ]},
                {"name": "W.Y.S.T", "items": [
                    "Gobble Bomb (R) can now be aimed up and down.",
                    "Ball Slam (G) travels less and has a smaller shockwave (240 radius, was 280).",
                    "Frenzy speed no longer gets stuck after a Ball Slam.",
                ]},
                {"name": "Doodlebob", "items": [
                    "Bowling Ball changes, and hiders can now erase the bomb.",
                ]},
                {"name": "Kolossos", "items": [
                    "F grab does 10 damage per hit.",
                ]},
                {"name": "All killers", "items": [
                    "Downed (bleeding out) players can no longer be targeted by any killer.",
                    "Downed killers can't use abilities or attack.",
                    "Killers can press buttons.",
                    "Killers can no longer climb.",
                    "Killers can no longer be disintegrated by the radioactive ball on the map.",
                ]},
            ]},
            {"title": "Hider class changes", "subs": [
                {"name": "Terrorist", "items": [
                    "Grapple Hook no longer wastes its cooldown if it fails to latch onto something.",
                    "Grapple Hook damage is now 1.",
                ]},
                {"name": "Doctor", "items": [
                    "Medkit can now heal hiders inside Rogue's camo bubble.",
                    "Mysterious Syringe fixes.",
                    "Tranquilizer: sleep time 4.5s, better hit detection, and it now works on NPCs and NextBots.",
                ]},
                {"name": "Boxer", "items": [
                    "New block shield visual and activation sound, and a new block pose.",
                    "Punch does 32 damage and uppercut 55, with no head hits.",
                    "The guard can't go up while punching, and you can't dash while blocking.",
                    "Footwork lasts 1s.",
                    "Block bar regen delay 2s.",
                ]},
                {"name": "Electro-Ray", "items": [
                    "Fires instantly, with no wait after letting go of fire.",
                    "Vortex is harder to interrupt and can set the hider down to the side.",
                    "Vortex and Coil energy costs reworked, and Vortex now has a cooldown.",
                    "Coil place time 0.5s.",
                    "Beam hit tick 0.1s.",
                ]},
                {"name": "Scout", "items": [
                    "Binoculars toggle with one click instead of hold.",
                    "Zoom no longer glitches or shows the viewmodel in your face.",
                ]},
                {"name": "Recon", "items": [
                    "Hotbar order is AWP, Portable Radar, Rappelling Gear.",
                    "The radar minigame takes 8 skill checks (was 10).",
                ]},
            ]},
            {"title": "Down & revive system", "subs": [
                {"name": "Willpower", "items": [
                    "A hider picked up by another hider can't take damage for 5s (8s after a Medkit revive).",
                    "Willpower stops every kill jumpscare and Executioner kill sequence.",
                    "Medkit revives also give willpower.",
                ]},
                {"name": "Self-revive fatigue", "text": "Getting yourself back up isn't free.", "items": [
                    "After a self-revive you are fatigued for 8 seconds.",
                    "Your walk and run speed are 80 lower.",
                    "The edges of your screen darken.",
                    "A charcoal cover drains across your health bar until the fatigue ends.",
                    "A Medkit self-revive gives willpower instead of fatigue.",
                ]},
                {"name": "Downs", "items": [
                    "Every down lasts 25s and costs a heart.",
                    "Nobody can be killed outright by someone else's hit anymore. A hit that would kill puts the player into a down instead.",
                    "Suicide while downed is no longer on SPACE. Bind a key with `bind <key> +bleedout_suicide`.",
                    "Ghosts can see hiders with rim light, and can no longer hit hittables.",
                ]},
            ]},
            {"title": "General gameplay", "subs": [
                {"name": "Combat", "items": [
                    "Hit effects: impact burst, flinch, hit slow, white ring and slash arc.",
                    "Better hit registration with lag compensation, capsule reach and a miss buffer.",
                    "Pill health regen is turned off.",
                    "Respawn no-collide lasts 2s.",
                ]},
                {"name": "Seeker", "items": [
                    "Rim light on the seeker.",
                    "Seeker hears jump thuds.",
                    "Sprint dust.",
                ]},
                {"name": "Anxiety (anti-camping)", "items": [
                    "Starts only after the grace period, with 45s before the warning and a radius of 1000.",
                    "Jumping no longer stalls the clock.",
                    "Louder heartbeat for killers.",
                ]},
                {"name": "Movement & other", "items": [
                    "Dash delay 2.5s, and a Superdash nerf.",
                    "Hearts and health bar rework.",
                    "Auto Unstuck is faster.",
                    "Versus spectate limits.",
                ]},
            ]},
            {"title": "UI & menu improvements", "subs": [
                {"items": [
                    "The main menu Controls page is split into General, Hider and Killer groups.",
                    "Main menu settings for sounds, name tags, speedometer and bhop counter.",
                    "New Colors tab for player models.",
                    "Killer timer style customization.",
                    "Killer menu previews and info for the new killers.",
                ]},
            ]},
        ],
    },
    {
        "version": "v0.2.0 Beta",
        "kind": "Major Beta Update",
        "groups": [
            {"title": "New content", "subs": [
                {"name": "New killer: Plushtrap", "items": [
                    "Plushtrap is now in the killer menu with a rotating 3D preview and ability descriptions.",
                    "Select him in the menu or with `!killer plushtrap`.",
                    "5-star Pursuer. Base movement speed 300, pill health 300 per hider.",
                ]},
                {"name": "New hider class: Alien", "text": "A new support class built around the Electro-Ray. Slightly slower movement, normal durability.", "items": [
                    "Electro-Ray: an energy weapon that damages killers.",
                    "Vortex (G): pulls hiders toward you, with an alternate mode that pulls killers and ghosts.",
                    "Xeno Coil (T): deploys Tesla towers that attack killers and heal nearby hiders.",
                    "Rocket Boots (passive): fly through the air with jet propulsion.",
                    "Custom class description and infographic, plus green Alien antennae on anyone carrying the Electro-Ray.",
                ]},
            ]},
            {"title": "Killer changes & balance", "subs": [
                {"name": "Herobrine", "items": [
                    "Primary attack damage 45 to 35.",
                    "Primary attacks only damage the intended target, not everyone nearby.",
                    "Killing attacks now always trigger the proper kill animation.",
                    "Fixed swing animation transitions and timing.",
                    "TNT is unchanged.",
                ]},
                {"name": "Phantom Bonnie", "items": [
                    "Dash damage 15 to 35.",
                    "Primary attack damage 35 to 50.",
                    "Hunting Bow knockback against him reduced to one-third.",
                ]},
                {"name": "Omnidroid", "items": [
                    "Fixed super armor sometimes staying active forever. It now always ends, however the jump is interrupted.",
                    "Fixed landing sometimes cancelling the jump early.",
                    "Fixed grabbed players staying in his hand after dying.",
                    "More accurate hitbox.",
                ]},
                {"name": "Slenderman", "items": [
                    "Entanglement's maximum tether distance 450 to 600 units.",
                    "The Gaze meter is smaller and moved so it no longer covers the round timer.",
                    "Removed leftover Space and E prompts from Dark Grasp.",
                ]},
                {"name": "Warden", "items": [
                    "Fixed his grab killing hiders who still had bleedouts remaining.",
                    "More accurate hitbox with less empty space around the model.",
                ]},
                {"name": "Locust", "items": [
                    "Fixed Channel Chaos sometimes leaving hiders permanently slowed.",
                    "Ghosts are no longer affected by the television's slow aura.",
                ]},
                {"name": "Redrawn Bendy", "items": [
                    "Fixed inconsistent camera behavior during kill animations, especially against downed hiders.",
                ]},
                {"name": "Retro Springtrap", "items": [
                    "Improved axe removal: pressing E repeatedly now works as well as holding it.",
                    "Fixed it not working for players who changed their Use key.",
                ]},
                {"name": "Large killers", "text": "Warden, Rolling Giant and Omnidroid.", "items": [
                    "Better hitbox fitting for big models.",
                    "Fixed some weapons registering hits from beyond the model.",
                    "Hunting Bow, Boxing Gloves and the tranquilizer syringe now use more accurate model-based hit detection.",
                ]},
            ]},
            {"title": "Ghost system rework", "intro": "A substantial overhaul built around a new Spirit resource.", "subs": [
                {"name": "Spirit", "items": [
                    "The deployment timer is replaced by a Spirit meter with a maximum of 60.",
                    "Spirit drains while deployed and regenerates 1 per second after the deployment cooldown.",
                    "Haunting a hider restores 15 Spirit, or 5 if the hider is already downed. It stacks on what you have, up to 60.",
                    "Spirit can fall below zero, and you have to recover before redeploying.",
                ]},
                {"name": "Deployment & retreat", "items": [
                    "25-second deployment cooldown after leaving the field. The first deployment still respects the 30-second grace period.",
                    "New deployment countdown.",
                    "New Retreat ability on G, available after 20 seconds deployed.",
                    "Retreating takes 3 seconds. You are frozen, can't haunt, and Spirit stops draining. It no longer restores Spirit.",
                    "Running out of Spirit starts the same retreat automatically.",
                    "New retreat effect with a rune circle, contracting rings, rising energy and a glowing disappearance.",
                ]},
                {"name": "Ghost combat & customization", "items": [
                    "Deployed ghosts have their own pill health. At zero they are banished instead of downed.",
                    "Being banished or killed while deployed costs 10 Spirit.",
                    "Subtle colored glow aura.",
                    "Hunting Bow knockback and wall pins now work on ghosts.",
                    "Customizable solid-colored ghost eyes, independent of body colors.",
                    "Ghost menu previews better match the in-game look.",
                    "Experimental option to hide ghost mouths.",
                ]},
            ]},
            {"title": "Hider class changes", "subs": [
                {"name": "Boxer", "items": [
                    "High Guard only blocks attacks from the front and sides. Attacks from behind go straight through.",
                    "High Guard and Footwork can't be activated during a killer's kill animation.",
                    "Maximum block time 1.25s to 5.25s, so blocking now takes careful resource management.",
                    "Perfect blocks must happen within 0.35s of raising the guard, and they stun the killer.",
                    "Other blocks still stop the damage but briefly knock both players back and lock the killer's primary attack. They cost 10% of the block meter.",
                    "Block recharge time 12s, with a 1.5s delay before it starts. A fully drained guard can't be used until it is completely recharged.",
                    "Updated High Guard's class description.",
                ]},
                {"name": "Survivor", "items": [
                    "Scout Binoculars show a dark smoke trail of where killers recently travelled, about 10 seconds of history.",
                    "Looking straight at a killer through them shows their current pill health.",
                    "Invisible and cloaked killers are not revealed.",
                    "Removed the unnecessary target-name text from the binoculars.",
                    "Taser stun 3s to 2.5s.",
                    "Monster Energy rebalanced: duration 10s to 8s, max speed 640 to 530, speed multiplier 2x to about 1.66x.",
                    "Fixed Monster Energy sometimes leaving players permanently faster.",
                ]},
                {"name": "Doctor", "items": [
                    "Medkit healing now takes 3 seconds of holding, with a progress bar the patient can see too.",
                    "The healer moves at half speed while healing.",
                    "Healing cancels if the target leaves range, the healer looks away, or either player is incapacitated.",
                    "A successful heal still restores 25 HP. Reviving teammates and self-reviving are unchanged.",
                    "Syringe now has 3 charges.",
                ]},
                {"name": "Inhuman", "text": "Blink is much safer.", "items": [
                    "Can't teleport onto the skybox or outside the map.",
                    "Can't pass through invisible walls or gaps your body can't fit through.",
                    "Can't climb invisible player-only collision surfaces.",
                    "If a blink ends with you stuck in geometry, you return to where you started.",
                    "Failed blinks don't use up the cooldown.",
                    "Better collision checks that still allow legitimate ledge climbs.",
                ]},
                {"name": "Rogue", "items": [
                    "Added the missing Rogue weapon-set file, so his Hunting Bow and movement settings reach server hosts.",
                ]},
            ]},
            {"title": "General gameplay", "subs": [
                {"name": "Killer hit registration", "items": [
                    "Better hit detection for the ghost and for all killers, with multiple line-of-sight checks so small obstacles cause fewer misses.",
                    "Small props and other players no longer block most attacks. Walls, closed doors and large obstacles still do.",
                    "Warden, Omnidroid and Rolling Giant can no longer hit hiders through walls.",
                    "Fixed hit detection for Wyst, Fredbear, The Thing, Springbonnie and Spring Freddy.",
                    "Weapon hit detection now matches the killers' real model boundaries more closely.",
                ]},
                {"name": "Doors", "items": [
                    "Seeker sprint-barging breaks doors during active rounds.",
                    "Broken doors fly off as harmless props and stay open until the round ends or a new one starts.",
                    "Hider door interactions are unchanged.",
                ]},
                {"name": "Flashlight", "items": [
                    "New flashlight status icon above the health bar, inspired by Left 4 Dead 2. Hidden for killers, dead players and spectators.",
                    "Your own beam is easier to see in bright areas. Adjust it with `hns_flashlight_boost` (default 3, set 0 to turn it off).",
                ]},
                {"name": "Danger flicker", "text": "Turn your flashlight on while looking down and it can warn you that a killer is close, with new flicker sounds and effects. 10-second cooldown between warnings.", "items": [
                    "One flicker: a killer is looking right at you.",
                    "Two flickers: a killer is within 700 units.",
                    "Three flickers: both.",
                    "No flicker: neither.",
                ]},
                {"name": "Seeker audio", "items": [
                    "Seekers hear hiders switch their flashlights on and off, from anywhere, like footsteps.",
                ]},
            ]},
            {"title": "UI & menu improvements", "subs": [
                {"name": "Killer menu", "items": [
                    "Fixed the search bar. It now searches every page, and page navigation hides while you search.",
                    "Added Plushtrap with a rotating 3D preview.",
                ]},
                {"name": "Class menu", "items": [
                    "Fixed the search bar.",
                    "Added the Alien and its infographic.",
                    "Updated the Survivor binocular and Boxer ability descriptions.",
                ]},
                {"name": "Other menus", "items": [
                    "Hitmarker menu: the color number boxes accept keyboard input again.",
                    "Fixed keyboard focus problems with text inputs in the main menu and its submenus.",
                ]},
            ]},
            {"title": "Additional fixes", "subs": [
                {"items": [
                    "Fixed a revive-system bug that could reset a player's movement speed after reviving someone.",
                    "Fixed the whole TNAF pill pack not appearing in the spawn menu.",
                    "Fixed ghost HUD elements disappearing behind the round's blindness effect.",
                    "Fixed several killer abilities wrongly targeting ghosts.",
                ]},
                {"name": "Admin tools", "items": [
                    "`!whyimmune` (console: `hns_whyimmune`) tells you why a killer is currently immune to damage.",
                    "`!forceghostspawn <player> [spirit]` force-deploys a ghost.",
                ]},
            ]},
        ],
    },
    {
        "version": "v0.1.0 Beta",
        "kind": "Initial release",
        "lead": "Hide and Seek, but the seeker is a killer with their own abilities, and hiders have to survive.",
        "groups": [
            {"title": "Hider classes", "intro": "Pick a class before the round each with its own loadout and playstyle. Pick yours with the hider menu."},
            {"title": "20+ killers", "intro": "Every killer plays differently, with their own abilities and kill animations. Pick yours with the killer menu."},
            {"title": "Versus mode", "intro": "Teams take turns playing killer and hiding across a series, with points to decide the winner. Playable ghost to support killers in versus mode."},
            {"title": "Movement", "intro": "Dashes and class movement abilities give hiders real ways to escape and outplay the killer."},
            {"title": "Balance", "intro": "Killers and hiders are tuned against each other, and numbers will keep getting adjusted through the beta."},
        ],
        "notice": ("Beta notice", "This is an early build, so expect bugs and rough edges. If something breaks, tell me in #bug-reports with what you were doing."),
        "thanks": "Thanks for playing!",
    },
]


def fmt(t):
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(t))
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)


def vid(p):
    return "v" + re.sub(r"[^0-9]+", "-", p["version"].split()[0]).strip("-")


def patch_page():
    jump = "".join(f'<a href="#{vid(p)}">{esc(p["version"].split()[0])}</a>' for p in PATCHES)
    rel = []
    for p in PATCHES:
        v, _, rest = p["version"].partition(" ")
        groups = []
        for g in p["groups"]:
            subs = []
            for s in g.get("subs", []):
                name = f'<h4>{fmt(s["name"])}</h4>' if s.get("name") else ""
                text = f'<p>{fmt(s["text"])}</p>' if s.get("text") else ""
                items = "<ul>" + "".join(f"<li>{fmt(i)}</li>" for i in s.get("items", [])) + "</ul>" if s.get("items") else ""
                subs.append(f'<div class="psub">{name}{text}{items}</div>')
            intro = f'<p class="gintro">{fmt(g["intro"])}</p>' if g.get("intro") else ""
            grid = f'<div class="subs">{"".join(subs)}</div>' if subs else ""
            groups.append(f'<section class="grp"><h3>{esc(g["title"])}</h3>{intro}{grid}</section>')
        lead = f'<p class="lead">{esc(p["lead"])}</p>' if p.get("lead") else ""
        tail = ""
        if p.get("notice"):
            tail += f'<div class="warn"><b>{esc(p["notice"][0])}</b><p>{esc(p["notice"][1])}</p></div>'
        if p.get("thanks"):
            tail += f'<p class="thanks">{esc(p["thanks"])}</p>'
        rel.append(f"""
      <article class="release" id="{vid(p)}">
        <h2><span class="ver">{esc(v)}</span> {esc(rest)}</h2>
        <p class="kind">{esc(p["kind"])}</p>
        {lead}{"".join(groups)}{tail}
      </article>""")
    return head("Patch notes - " + SITE_NAME, "What changed in each update of Fight or Flight : Hide N Seek.", CSS, "") + f"""
  <main>
    <div class="pagehead">
      <a class="backlink" href="index.html">&larr; Back</a>
      <h1>Patch notes</h1>
      <p>What changed in each update.</p>
      <nav class="jump" aria-label="Versions">{jump}</nav>
    </div>

    <section class="releases">{"".join(rel)}
    </section>
  </main>
""" + foot()


# The How to play page. Part 1: the main menu, how you choose everything. Part 2: how a round goes.
# `code` works in text.
HOWTO = {
    "lead": "Hide and Seek, but the seeker is a killer with their own abilities, and hiders have to survive. Everything you choose, you choose in the main menu.",
    "menu_title": "Start here: the main menu",
    "menu_intro": "The main menu is where you pick your class or killer, set your keys and change your settings.",
    "menu_steps": [
        ("Open it", "Type `!mainmenu` in chat (or `/mainmenu`). You can also set a key for it under Controls. The same key closes it again."),
        ("Pick Loadouts", "Press LOADOUTS, then choose Hiders, Killers or Ghosts."),
        ("Choose your class or killer", "Hiders: press CHOOSE CLASS and pick a hider class. Killers: press CHOOSE KILLER and pick the killer you want to play when it's your turn. Every page shows what each one can do, and every one has a BACK button (Esc works too)."),
        ("Set your keys", "Press CONTROLS and pick a key for each action, so everything is where you want it."),
    ],
    "shortcuts": "Chat shortcuts: `!classes` opens the hider menu, `!killers` opens the killer menu, `!killer <name>` picks a killer directly, and `!ghost` opens the ghost menu.",
    "sections_title": "What's in the main menu",
    "sections": [
        ("Loadouts", [
            "Hiders: pick your hider class and see what each one brings.",
            "Killers: pick the killer you want to play.",
            "Ghosts: pick your ghost's variant, colour and haunt. Versus modes only.",
        ]),
        ("Customization", [
            "Player model: pick the model you play as.",
            "Crosshair: shape, size, colour and outline.",
            "Hitmarker: hit sound, shape, size and colour.",
            "Timer: colours, font and effects. Everyone sees it when you're the killer.",
        ]),
        ("Controls", [
            "General: player model selector, ping menu (hold to open the wheel), and the key for the main menu.",
            "Hider: Dash (Z), Shove (V), Self-Revive (Left Ctrl) and Give Up (hold, while downed).",
            "Killer: Killer Climb (Left Alt, hold) and Tunnel Vision (switch between first and third person).",
        ]),
        ("Settings", [
            "Switches for the speedometer, name tags, bhop counter, dash arm animation, precise weapon switching and menu sounds.",
            "Each one is saved on your computer.",
        ]),
    ],
    "round_title": "How a round goes",
    "round_steps": [
        ("Grace period", "Every round starts with 30 seconds where the killer is blind and slowed. Hiders run and find a spot."),
        ("The hunt begins", "The killer is released and goes after the hiders with their abilities. Hiders use their classes abilities as well as various movement techniques available to the game mode in order to survive."),
        ("Getting downed", "A killer's hit downs a hider. You bleed out for 25 seconds and it costs a heart. A teammate can pick you up while you're downed."),
        ("Fighting back", "Hiders wear down the killer's health with their weapons. At zero the killer is downed and stunned, and time comes off the round timer."),
        ("Winning", "Hiders win by surviving until the timer runs out. The killer wins by taking every hider down."),
    ],
    "note": ("Versus mode", "Teams take turns playing killer and hiding across a series, and points decide the winner. A playable ghost supports the killer."),
}


def howto_page():
    def steps(lst):
        return "<ol class=\"steps\">" + "".join(f"<li><div><b>{esc(t)}</b><span>{fmt(x)}</span></div></li>" for t, x in lst) + "</ol>"
    cards = "".join(
        f'<div class="psub"><h4>{esc(n)}</h4><ul>' + "".join(f"<li>{fmt(i)}</li>" for i in items) + "</ul></div>"
        for n, items in HOWTO["sections"])
    nh, nt = HOWTO["note"]
    return head("How to play - " + SITE_NAME, "How to use the main menu and how a round of Fight or Flight : Hide N Seek goes.", CSS, "") + f"""
  <main>
    <div class="pagehead">
      <a class="backlink" href="index.html">&larr; Back</a>
      <h1>How to play</h1>
      <p>{esc(HOWTO["lead"])}</p>
    </div>

    <section>
      <h2>{esc(HOWTO["menu_title"])}</h2>
      <p>{esc(HOWTO["menu_intro"])}</p>
      {steps(HOWTO["menu_steps"])}
      <p class="note">{fmt(HOWTO["shortcuts"])}</p>
    </section>

    <section>
      <h2>{esc(HOWTO["sections_title"])}</h2>
      <div class="subs" style="margin-top:0">{cards}</div>
    </section>

    <section>
      <h2>{esc(HOWTO["round_title"])}</h2>
      {steps(HOWTO["round_steps"])}
      <div style="margin-top:16px;padding:18px 20px;background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:4px"><b style="display:block;margin-bottom:2px;font:700 1.3rem/1.15 var(--display);letter-spacing:.05em;text-transform:uppercase">{esc(nh)}</b><span style="color:var(--muted)">{esc(nt)}</span></div>
    </section>
  </main>
""" + foot()


def build(menu_path, out, class_path=None):
    T = load_tables(menu_path)
    desc = to_py(T["KILLER_DESCRIPTIONS"])
    roles = to_py(T["KILLER_ROLES"])
    diff = to_py(T["KILLER_DIFFICULTY"])
    info = to_py(T["KILLER_INFOGRAPHICS"])
    names = sorted(desc.keys(), key=lambda n: slug(n))
    os.makedirs(os.path.join(out, "killers"), exist_ok=True)
    os.makedirs(os.path.join(out, "models"), exist_ok=True)
    open(os.path.join(out, "site.css"), "w", encoding="utf-8").write(CSS)

    hider_names = []
    hider_cards = ""
    hider_data = None
    if class_path:
        CT = load_class_tables(class_path)
        h_desc = to_py(CT["CLASS_DESCRIPTIONS"])
        h_diff = to_py(CT["CLASS_DIFFICULTY"])
        h_info = to_py(CT["CLASS_INFOGRAPHICS"])
        hider_names = [k for k in HIDER_ORDER if k in h_desc] + [k for k in sorted(h_desc) if k not in HIDER_ORDER]
        hider_data = (h_desc, h_diff, h_info)
        hider_cards = "\n".join(
            f'        <li><a href="hiders/{k}.html"><span class="nm">{esc(k.title())}</span>'
            + (f'<span class="tag diff" title="Difficulty {int(h_diff.get(k, 0))} of 5">{"★" * int(h_diff.get(k, 0))}</span>' if h_diff.get(k) else "")
            + '</a></li>'
            for k in hider_names)
        os.makedirs(os.path.join(out, "hiders"), exist_ok=True)
    hiders_section = ""
    if hider_names:
        hiders_section = f"""    <section id="hiders">
      <h2>Meet the hiders!</h2>
      <p>{len(hider_names)} classes to choose from before the round, each with its own loadout and playstyle. See every class's gear and abilities.</p>
      <div class="cta" style="margin-top:0"><a class="btn primary" href="hiders.html">Meet the hiders</a></div>
    </section>
"""

    # ---------------- index
    cards = "\n".join(
        f'        <li><a href="killers/{slug(n)}.html"><span class="nm">{esc(n)}</span>{role_tag(roles.get(n))}</a></li>'
        for n in names)
    index = head(SITE_NAME, LEDE, CSS, "") + f"""
  <main>
    <div class="hero">
      <h1><span class="blood">Fight</span> <span class="or">or</span> <span class="blood flip">Flight</span></h1>
      <p class="sub">Hide N Seek</p>
      <p class="lede">{esc(LEDE)}</p>
      <div class="cta">
        <a class="btn primary" href="{INSTALLER}">Download installer</a>
        <a class="btn" href="{DISCORD}" target="_blank" rel="noopener">Join the Discord</a>
        <a class="btn" href="#install">How to install</a>
      </div>
      <p class="whylink">Wondering why there's an installer? <a href="why.html">Here's why</a>.</p>
    </div>

    <section id="killers">
      <h2>Meet the killers!</h2>
      <p>{len(names)} killers to choose from, each one playing differently. See every killer's stats and abilities.</p>
      <div class="cta" style="margin-top:0"><a class="btn primary" href="killers.html">Meet the killers</a></div>
    </section>

{hiders_section}
    <section id="install">
      <h2>Install it</h2>
      <p>The installer puts every addon straight into your Garry's Mod folder. It takes about a minute.</p>
      <ol class="steps">
        <li><div><b>Download the installer</b><span>Press Download installer on this page. Open <code>{INSTALLER}</code> from your Downloads folder. It works from anywhere.</span></div></li>
        <li><div><b>Press Install / Update</b><span>It finds your Garry's Mod folder on its own. If it can't, press Change and pick the <code>garrysmod\\addons</code> folder.</span></div></li>
        <li><div><b>Launch the game</b><span>When the bar finishes, press Launch Garry's Mod. To update later, open the installer again and press Install / Update.</span></div></li>
      </ol>
      <div class="cta"><a class="btn primary" href="{INSTALLER}">Download installer</a></div>
      <p class="note">Windows may warn that the installer is from an unknown publisher. Press More info, then Run anyway.</p>
      <p class="whylink"><a href="why.html">Why use an installer?</a></p>
    </section>

    <section id="discord">
      <h2>Come play</h2>
      <p>Updates, matches and bug reports all happen on the Discord.</p>
      <div class="cta" style="margin-top:0"><a class="btn primary" href="{DISCORD}" target="_blank" rel="noopener">Join the Discord</a></div>
    </section>
  </main>
""" + foot()
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(index)

    open(os.path.join(out, "how-to-play.html"), "w", encoding="utf-8").write(howto_page())

    # ---------------- hiders page
    if hider_names:
        hiders_page = head("Meet the Hiders! - " + SITE_NAME,
                           f"All {len(hider_names)} hider classes in Fight or Flight : Hide N Seek, with their gear and abilities.", CSS, "") + f"""
  <main>
    <div class="pagehead">
      <a class="backlink" href="index.html">&larr; Back</a>
      <h1>Meet the Hiders!</h1>
      <p>{len(hider_names)} classes to choose from before the round, each with its own loadout and playstyle. Pick one to see their gear.</p>
    </div>

    <section>
      <ul class="roster">
{hider_cards}
      </ul>
    </section>
  </main>
""" + foot()
        open(os.path.join(out, "hiders.html"), "w", encoding="utf-8").write(hiders_page)

    # ---------------- killers page
    killers_page = head("Meet the Killers! - " + SITE_NAME,
                        f"All {len(names)} killers in Fight or Flight : Hide N Seek, with their stats and abilities.", CSS, "") + f"""
  <main>
    <div class="pagehead">
      <a class="backlink" href="index.html">&larr; Back</a>
      <h1>Meet the Killers!</h1>
      <p>{len(names)} killers to choose from, each one playing differently. Pick one to see their abilities.</p>
    </div>

    <section>
      <ul class="roster">
{cards}
      </ul>
    </section>
  </main>
""" + foot()
    open(os.path.join(out, "killers.html"), "w", encoding="utf-8").write(killers_page)

    # ---------------- why page
    why = head("Why an installer? - " + SITE_NAME,
               "Why Fight or Flight : Hide N Seek uses an installer instead of Steam Workshop addons.", CSS, "") + f"""
  <main>
    <div class="pagehead">
      <a class="backlink" href="index.html">&larr; Back</a>
      <h1>Why an installer?</h1>
      <p>Most Garry's Mod content comes from the Steam Workshop. This gamemode doesn't, and here's why.</p>
    </div>

    <section>
      <ul class="why">
        <li><b>Some addons can't go on the Workshop</b>The gamemode includes modified versions of other people's addons and content. The Workshop only accepts content you made or have permission to upload, and reuploads risk being taken down. An installer lets all of it still be shared in one place.</li>
        <li><b>One click, everything</b>No subscribing to dozens of separate addons and hoping you got them all.</li>
        <li><b>Everyone on the same version</b>Every player gets the same versions of every addon, so nothing breaks because of an older or different copy.</li>
        <li><b>Small, fast updates</b>After the first install it only downloads the addons that changed, so most updates take seconds.</li>
        <li><b>Updates the moment they're out</b>New killers and fixes reach you as soon as they're released, with no waiting on a review.</li>
        <li><b>Safe and simple</b>It only downloads from this project's <a href="{REPO}/releases/tag/mods" target="_blank" rel="noopener">GitHub release</a> and only writes into your <code>garrysmod\\addons</code> folder. The installer's <a href="{REPO}/tree/main/tools/installer" target="_blank" rel="noopener">source code</a> is on GitHub if you want to check.</li>
        <li><b>Prefer to install by hand?</b>Every addon is a separate zip on the <a href="{REPO}/releases/tag/mods" target="_blank" rel="noopener">GitHub release page</a>. Download the ones you want and unzip each into its own folder inside <code>garrysmod\\addons</code>, named after the zip (for example <code>core_HNS.zip</code> goes in <code>addons\\core_HNS</code>).</li>
      </ul>
      <div class="cta" style="margin-top:28px">
        <a class="btn primary" href="{INSTALLER}">Download installer</a>
        <a class="btn" href="index.html#install">How to install</a>
      </div>
    </section>
  </main>
""" + foot()
    open(os.path.join(out, "why.html"), "w", encoding="utf-8").write(why)
    open(os.path.join(out, "patch-notes.html"), "w", encoding="utf-8").write(patch_page())

    # ---------------- killer pages
    for i, n in enumerate(names):
        s = slug(n)
        d = desc[n]
        stats = "".join(
            f'<li><span>{esc(clean(x["label"]))}</span><b>{esc(clean(x["value"]))}</b></li>' for x in d.get("stats", []))
        items = []
        for it in d.get("items", []):
            m = re.match(r"^(.*?)\s*\(([^)]+)\)\s*$", clean(it["name"]))
            if m:
                nm, key = m.group(1), m.group(2)
                kc = "key passive" if key.strip().upper() == "PASSIVE" else "key"
                keyhtml = f'<span class="{kc}">{esc(key.title() if key.strip().upper() == "PASSIVE" else key)}</span>'
            else:
                nm, keyhtml = clean(it["name"]), ""
            items.append(f'<li><div class="an">{esc(nm)}{keyhtml}</div><p>{esc(clean(it["desc"]))}</p></li>')
        stars_n = int(diff.get(n, 0) or 0)
        stars = ""
        if stars_n:
            stars = ('<span class="stars" title="Difficulty %d of 5" aria-label="Difficulty %d of 5"><b>%s</b>%s<small>Difficulty</small></span>'
                     % (stars_n, stars_n, "★" * stars_n, "★" * (5 - stars_n)))
        text = info.get(n, "")
        paras = [p.strip() for p in str(text).split("\n\n") if p.strip()]
        tagline = paras[0] if paras else ""
        overview = "".join(f"<p>{esc(clean(p))}</p>" for p in paras[1:])
        prev_n = names[i - 1] if i > 0 else None
        next_n = names[i + 1] if i < len(names) - 1 else None
        pager = '<nav class="pager" aria-label="More killers">'
        pager += (f'<a href="{slug(prev_n)}.html"><small>Previous</small><b>{esc(prev_n)}</b></a>' if prev_n else "<span></span>")
        pager += (f'<a class="next" href="{slug(next_n)}.html"><small>Next</small><b>{esc(next_n)}</b></a>' if next_n else "")
        pager += "</nav>"
        page_desc = (tagline + " " if tagline else "") + f"{n} in {SITE_NAME}: stats and abilities."
        body = f"""
  <main>
    <a class="crumb" href="../killers.html">&larr; All killers</a>
    <article class="k">
      <div class="stage" id="stage">
        <span class="initial" aria-hidden="true">{esc(n.replace("The ", "")[:1])}</span>
        <video id="spin" autoplay loop muted playsinline preload="auto" hidden aria-label="{esc(n)} model">
          <source src="../models/{s}.webm" type="video/webm">
          <source src="../models/{s}.mp4" type="video/mp4">
        </video>
      </div>
      <div>
        <h1>{esc(n)}</h1>
        <div class="meta">{role_tag(roles.get(n))}{stars}</div>
        {f'<p class="tagline">{esc(clean(tagline))}</p>' if tagline else ""}
        <ul class="stats">{stats}</ul>
        <h2 class="abil">Abilities</h2>
        <ul class="abilities">
          {chr(10).join("          " + x for x in items).strip()}
        </ul>
        {f'<div class="over">{overview}</div>' if overview else ""}
      </div>
    </article>
    {pager}
  </main>
  <script>
    // Shows the spinning model once its video file exists; otherwise the big initial stays.
    (function () {{
      var v = document.getElementById("spin");
      if (!v) return;
      function show() {{
        v.hidden = false;
        var i = document.querySelector(".stage .initial");
        if (i) i.style.visibility = "hidden";
        var p = v.play(); if (p && p.catch) p.catch(function () {{}});
      }}
      v.addEventListener("loadeddata", show);
      if (v.readyState >= 2) show();
    }})();
  </script>
"""
        page = head(f"{n} | {SITE_NAME}", page_desc, CSS, "../") + body + foot()
        open(os.path.join(out, "killers", s + ".html"), "w", encoding="utf-8").write(page)
    # ---------------- hider class pages
    if hider_data:
        h_desc, h_diff, h_info = hider_data
        for k in hider_names:
            d = h_desc[k]
            nm_title = k.title()
            stat_rows = []
            for line in str(d.get("stats", "")).split("\n"):
                if ":" in line:
                    a, b = line.split(":", 1)
                    stat_rows.append(f'<li><span>{esc(a.strip())}</span><b>{esc(b.strip())}</b></li>')
            items = []
            for it in (to_py(d["items"]) if hasattr(d.get("items"), "items") else d.get("items", [])):
                nm = clean(it["name"])
                key = ""
                m = re.match(r"^(.*?)\s*\(([^)]+)\)\s*$", nm)
                if m:
                    nm, key = m.group(1), m.group(2)
                if it.get("prefix") and "PASSIVE" in str(it["prefix"]).upper():
                    key = "PASSIVE"
                kc = "key passive" if key.strip().upper() == "PASSIVE" else "key"
                keyhtml = f'<span class="{kc}">{esc(key.title() if key.strip().upper() == "PASSIVE" else key)}</span>' if key else ""
                text = esc(str(it["desc"]).strip()).replace("\n\n", "<br><br>").replace("\n", "<br>")
                items.append(f'<li><div class="an">{esc(nm)}{keyhtml}</div><p>{text}</p></li>')
            stars_n = int(h_diff.get(k, 0) or 0)
            stars = ""
            if stars_n:
                stars = ('<span class="stars" title="Difficulty %d of 5" aria-label="Difficulty %d of 5"><b>%s</b>%s<small>Difficulty</small></span>'
                         % (stars_n, stars_n, "★" * stars_n, "★" * (5 - stars_n)))
            paras = [x.strip() for x in str(h_info.get(k, "")).split("\n\n") if x.strip()]
            tagline = paras[0] if paras else ""
            overview = "".join(f"<p>{esc(clean(x))}</p>" for x in paras[1:])
            i = hider_names.index(k)
            prev_k = hider_names[i - 1] if i > 0 else None
            next_k = hider_names[i + 1] if i < len(hider_names) - 1 else None
            pager = '<nav class="pager" aria-label="More classes">'
            pager += (f'<a href="{prev_k}.html"><small>Previous</small><b>{esc(prev_k.title())}</b></a>' if prev_k else "<span></span>")
            pager += (f'<a class="next" href="{next_k}.html"><small>Next</small><b>{esc(next_k.title())}</b></a>' if next_k else "")
            pager += "</nav>"
            page_desc = (tagline + " " if tagline else "") + f"The {nm_title} hider class in {SITE_NAME}: stats and gear."
            body = f"""
  <main>
    <a class="crumb" href="../hiders.html">&larr; All hider classes</a>
    <article class="k hk">
      <div>
        <h1>{esc(nm_title)}</h1>
        <div class="meta"><span class="tag hider">Hider</span>{stars}</div>
        {f'<p class="tagline">{esc(clean(tagline))}</p>' if tagline else ""}
        <ul class="stats">{"".join(stat_rows)}</ul>
        <h2 class="abil">Gear &amp; abilities</h2>
        <ul class="abilities">
          {chr(10).join("          " + x for x in items).strip()}
        </ul>
        {f'<div class="over">{overview}</div>' if overview else ""}
      </div>
    </article>
    {pager}
  </main>
"""
            page = head(f"{nm_title} | {SITE_NAME}", page_desc, CSS, "../") + body + foot()
            open(os.path.join(out, "hiders", k + ".html"), "w", encoding="utf-8").write(page)

    print("Built %d killer pages, %d hider pages + index" % (len(names), len(hider_names)))
    return names


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    build(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else None)
