# -*- coding: utf-8 -*-
"""
生成首关音效（纯合成，不依赖外部素材）
输出到 首关关卡/音频/sfx/
  step1-3 脚步 / attack 挥击 / hit 命中 / hurt 受伤 / die 倒地
  door 开门 / paper 翻纸 / alert 警觉 / wake 舱盖开启 / amb 环境底噪(循环)
"""
import os
import wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "首关关卡", "音频", "sfx")
SR = 22050


def save(name, x, sr=SR):
    x = np.asarray(x, dtype=np.float32)
    peak = np.abs(x).max()
    if peak > 0:
        x = x * (0.86 / peak)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("  %-10s %.2fs  %d bytes" % (name, len(x) / sr, os.path.getsize(p)))


def t(dur, sr=SR):
    return np.linspace(0, dur, int(sr * dur), endpoint=False)


def env(n, a=0.005, d=1.0, sr=SR):
    """attack-decay 包络"""
    e = np.ones(n)
    na = max(1, int(a * sr))
    e[:na] = np.linspace(0, 1, na)
    nd = max(1, int(n * d))
    e[na:na + nd] = np.exp(-3.2 * np.linspace(0, 1, min(nd, n - na)))
    if na + nd < n:
        e[na + nd:] = 0
    return e


def lp(x, cut):
    """一阶低通"""
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.zeros_like(x); acc = 0
    for i, v in enumerate(x):
        acc = a * acc + (1 - a) * v
        y[i] = acc
    return y


def hp(x, cut):
    return x - lp(x, cut)


def noise(n, seed):
    rng = np.random.default_rng(seed)
    return rng.normal(0, 1, n)


def footstep(seed, pitch=1.0, vol=1.0):
    tt = t(0.16)
    n = len(tt)
    thump = np.sin(2 * np.pi * (95 * pitch) * tt) * np.exp(-18 * tt)
    click = hp(noise(n, seed), 1800) * np.exp(-45 * tt) * 0.35
    bright = np.sin(2 * np.pi * (620 * pitch) * tt) * np.exp(-32 * tt) * 0.18
    return (thump * 0.75 + click + bright) * vol


def attack():
    tt = t(0.26); n = len(tt)
    sweep = np.sin(2 * np.pi * np.cumsum(np.linspace(900, 240, n)) / SR) * 0.35
    air = hp(noise(n, 11), 1200) * 0.5
    e = np.exp(-6.5 * tt)
    return (sweep * e + air * e * 0.7)


def hit():
    tt = t(0.22); n = len(tt)
    body = np.sin(2 * np.pi * np.cumsum(np.linspace(320, 120, n)) / SR) * np.exp(-16 * tt)
    crunch = noise(n, 21) * np.exp(-28 * tt) * 0.55
    metal = np.sin(2 * np.pi * 1480 * tt) * np.exp(-22 * tt) * 0.25
    return body * 0.8 + crunch + metal


def hurt():
    tt = t(0.42); n = len(tt)
    thud = np.sin(2 * np.pi * np.cumsum(np.linspace(140, 70, n)) / SR) * np.exp(-7 * tt)
    rasp = lp(noise(n, 31), 900) * np.exp(-5 * tt) * 0.35
    return thud * 0.9 + rasp


def die():
    tt = t(1.25); n = len(tt)
    fall = np.sin(2 * np.pi * np.cumsum(np.linspace(190, 40, n)) / SR) * np.exp(-3 * tt)
    glass = hp(noise(n, 41), 2400) * np.exp(-14 * tt) * 0.5
    rumble = lp(noise(n, 42), 120) * np.exp(-4 * tt) * 0.5
    return fall * 0.55 + glass + rumble


def door():
    tt = t(1.0); n = len(tt)
    slide = lp(noise(n, 51), 520) * 0.45
    hum = np.sin(2 * np.pi * 130 * tt) * 0.2
    latch = np.zeros(n)
    for start, amp in ((0.02, 1.0), (0.93, 0.8)):
        i0 = int(start * SR); seg = min(int(0.05 * SR), n - i0)
        latch[i0:i0 + seg] += hp(noise(seg, 52 + i0), 3000) * amp * np.exp(-30 * t(seg / SR))
    e = np.minimum(1, np.linspace(0, 1, n) * 6) * np.exp(-2.2 * tt)
    return (slide + hum) * e * 0.8 + latch * 0.5


def paper():
    tt = t(0.55); n = len(tt)
    rustle = hp(noise(n, 61), 900) * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 7 * tt)))
    flap = lp(noise(n, 62), 400) * 0.3
    return (rustle * 0.55 + flap) * np.exp(-3.4 * tt)


def alert():
    tt = t(0.5); n = len(tt)
    out = np.zeros(n)
    for start in (0.0, 0.26):
        i0 = int(start * SR); seg = min(int(0.12 * SR), n - i0)
        x = np.sin(2 * np.pi * 1180 * t(seg / SR)) * np.exp(-9 * t(seg / SR))
        out[i0:i0 + seg] += x
    return out * 0.6 + lp(noise(n, 71), 300) * 0.15


def wake():
    tt = t(1.1); n = len(tt)
    hiss = hp(noise(n, 81), 1500) * np.exp(-3 * tt) * 0.5
    clunk = np.sin(2 * np.pi * np.cumsum(np.linspace(240, 110, n)) / SR) * np.exp(-9 * tt)
    pump = lp(noise(n, 82), 700) * (1 - np.exp(-8 * tt)) * np.exp(-2.6 * tt) * 0.4
    return hiss + clunk * 0.6 + pump


def amb(dur=20.0):
    n = int(SR * dur)
    tt = np.linspace(0, dur, n, endpoint=False)
    base = lp(noise(n, 91), 260) * 0.35
    hum = (np.sin(2 * np.pi * 54 * tt) * 0.12 + np.sin(2 * np.pi * 108 * tt) * 0.05)
    # 滴水
    drip = np.zeros(n)
    for k in range(6):
        i0 = int((1.4 + k * 3.1) * SR)
        if i0 + int(0.09 * SR) >= n: break
        seg = int(0.09 * SR)
        x = np.sin(2 * np.pi * np.cumsum(np.linspace(1500, 700, seg)) / SR) * np.exp(-26 * np.linspace(0, 1, seg))
        drip[i0:i0 + seg] += x * 0.25
    x = base + hum + drip
    # 首尾交叉淡化，保证循环无缝
    fade = int(0.5 * SR)
    head = x[:fade].copy(); tail = x[-fade:].copy()
    x[:fade] = head * np.linspace(0, 1, fade) + tail * np.linspace(1, 0, fade)
    x[-fade:] = x[-fade:] * np.linspace(1, 0.55, fade)
    return x


if __name__ == "__main__":
    print("out:", OUT)
    save("step1", footstep(1, 1.00, 0.9))
    save("step2", footstep(2, 0.92, 1.0))
    save("step3", footstep(3, 1.08, 0.8))
    save("attack", attack())
    save("hit", hit())
    save("hurt", hurt())
    save("die", die())
    save("door", door())
    save("paper", paper())
    save("alert", alert())
    save("wake", wake())
    save("amb", amb(20.0))
