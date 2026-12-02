<p align="center">
  <img src="assets/logo/onetake-icon.svg" alt="onetake icon" width="120">
</p>

<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/onetake-wordmark-on-cream.svg">
    <img src="assets/logo/onetake-wordmark.svg" alt="onetake" height="90">
  </picture>
</h1>

> **Motion films that never cut to the next slide.** A Claude Agent Skill that makes product launch films, teasers and feature demos where every beat grows out of the one before — one continuous take, not a stack of scenes.
> **一镜到底的连贯动效。** 做产品发布片、预告片、功能演示：每一个画面都从上一个画面里长出来，是一整条连续的镜头，而不是一张张轮流出场的"PPT"。

[![License: PolyForm Noncommercial](https://img.shields.io/badge/License-PolyForm%20Noncommercial%201.0.0-lightgrey.svg)](LICENSE)
[![Type](https://img.shields.io/badge/Type-Agent%20Skill-333.svg)](SKILL.md)
[![Version](https://img.shields.io/badge/Version-2.0-2b7fff.svg)](#whats-new-in-20)
[![Cases](https://img.shields.io/badge/Cases-13%20films-orange.svg)](cases/)
[![Continuity](https://img.shields.io/badge/Continuity-measured%20per%20boundary-brightgreen.svg)](scripts/verify_promo.py)

**▶ Free for noncommercial use. Making films for clients or a business? [onetake Pro](https://onetakemotion.com) adds a commercial licence and the films' source — $79, one time. Bought 1.x? 2.0 is $49 for you.**\
**▶ 免费版仅限非商业用途。接客户的活或公司使用，请用 [onetake Pro](https://onetakemotion.com)：商业授权，加片子的完整源码，一次性 $79；1.x 用户升级 2.0 只要 $49。**\
**▶ New films → [@paojiaofty](https://x.com/paojiaofty) on X**

![onetake 2.0 launch](assets/hero-2.gif)

<sub>The end of onetake 2.0's launch film. The camera pulls back and the whole film turns out to be the last reply in an agent window: four one-line prompts, four films. One push into the input, and the wordmark draws itself. No cut, not one frame recorded. [Full film →](cases/onetake-2-launch-36s/onetake-2-launch.mp4)</sub>

<a name="whats-new-in-20"></a>
### What's new in 2.0

- 🎬 **UI reels, a new kind of film.** The product's own components each do the one thing they are known for, carried by one thread. 2.0's launch film is one: three agent apps rebuilt in HTML on one take, a faint halo carrying every beat ([▶ film](cases/onetake-2-launch-36s/onetake-2-launch.mp4) · [📖 breakdown](cases/onetake-2-launch-36s/README.md)). The method: [`references/ui-reel.md`](references/ui-reel.md), 30 reels measured.
- 🔍 **Sharp, readable UI.** `render.py --plate` keeps rebuilt UI crisp while the camera creeps; a read gate fails a render whose reading windows move; `legible.py` checks every word is big enough while it is meant to be read.
- 🎵 **Sound-led scoring.** `music_map.py` maps a track (BPM, bars, drop-outs, key); the picture breathes in the song's own gaps, and every action the eye follows gets its own recorded sound.
- 🧊 **Real 3D and game footage.** `step_record.py` records a live WebGL page or game on a stepped clock, with real 180° shutter blur.
- 🔥 **Move library 1.2.** A heat set (`heatType`, `glowPress`, `bracketSwap`, `chase`, `cornerChase`), a thermal look, and real photos as material: false colour, threshold reveals, mosaics.

**2.0 更新了什么**

- 🎬 **UI reel 界面短片，新片型。** 产品自己的组件轮流做各自最拿手的动作，由一条线索串起来。2.0 发布片就是一条：三个 Agent App 用 HTML 重建，一镜到底，一圈淡淡的光晕接住每个画面。方法见 `references/ui-reel.md`，实测 30 条。
- 🔍 **界面锐利，字看得清。** `--plate` 渲染让镜头慢推时界面不糊；阅读窗口里画面在动就判渲染失败；`legible.py` 检查每个字在该读的时候够不够大。
- 🎵 **音效驱动的配乐。** `music_map.py` 读出曲子的速度、小节、停顿和调性；画面在歌自己的空拍里换气，眼睛跟着的每个动作都有自己的真实音效。
- 🧊 **真实 3D 与游戏素材。** `step_record.py` 按步进时钟录制 WebGL 页面或游戏，带真实快门模糊。
- 🔥 **动作库 1.2。** heat 动效组、热成像配色，以及把真实照片当素材：伪彩色、阈值显影、马赛克。

---

[English](#english) | [中文说明](#chinese)

---

<a name="english"></a>
## English

### The problem: motion that falls apart

Most motion videos an AI makes today — and most template tools — come out **loose**. Title card, fade, UI shot, fade,
feature card, fade, logo. Each shot can look fine and the whole still reads like a slideshow, because nothing
connects one beat to the next: scenes *replace* each other.

### What onetake does differently: every beat is carried

onetake treats the boundary between two beats as the thing to design. At every boundary, **something on screen
survives and visibly becomes the next beat**:

- the prompt bar **opens into** the app window; the window **reflows into** the phone;
- a bar **collapses into a line**, the line **shoots across** the desk and **becomes the first grid line** of the next film;
- a card **grows into** the page; a stage **opens from** the character; the camera **pushes through** a card until it *is* the next scene;
- at the end, the cast **folds into** the lockup — in the launch film, the block cursor **writes the name** in one stroke;
- in the 2.0 film, the send key **leaves as a dot** and **opens into** the next line, and a faint halo **travels** from element to element across three apps.

And **one camera holds it all together**. It never cuts: it follows the subject a beat ahead, whips to where the next
thing will land, floats like a hand-held operator and shakes when something hits — then holds dead still, because rests
are what make the moves land.

### Continuity is measured, not hoped for

Every film is checked by an oracle before a human watches it. `probe.py` records what is on screen in every frame, finds
each boundary, and asks what carried across it. A film whose beats replace each other fails.

| film | verdict | continuity (carry score) |
|---|---|---|
| an earlier launch film, v1 — perfect rhythm, still a slideshow | rejected | **0.00** |
| the same film, v2 | rejected | **0.40** |
| the same film, v3 — every beat grows out of the last | accepted | **0.75** |
| onetake launch film | accepted | **0.83** |

The same oracle fails uniform cadence (shots all the same length), no stillness, clipped audio, fast moves without
motion blur, and a subject that leaves the frame.

### What makes it look finished

- **Real UI, rebuilt.** The product's interface is rebuilt in HTML from screenshots and sits on the camera's plane, so the camera can fly into it at any zoom. No screen recording.
- **Measured moves.** 40-odd moves (springs, entrances, carries, contact, sims, camera, fluid grounds, heat), each a pure function of time with its speed curve measured — never a hand-rolled ease.
- **Real motion blur.** Every moving frame is several captures across an open 180° shutter, averaged in linear light. Fast moves smear instead of strobing.
- **Sound in one room.** Foley and synthesis placed from the film's own events, in one reverb, ducking the music under the hits.
- **Deterministic.** Seek to any time, get the same frame. Drafts at 1080p30, finals at 4K60.

### 🌟 Films made with it

13 films. Every case ships the finished film and a breakdown (concept, beat sheet, numbers, what was rejected and
why). The films' source code is not included.

<table>
  <tr><th colspan="3" align="left">UI reel</th></tr>
  <tr>
    <td width="33%" align="center"><b>onetake 2.0</b><br/><img src="assets/cases/onetake-2.gif" width="100%"/><br/>
      <sub>Three agent apps rebuilt in HTML on one lateral take; a faint halo carries every beat; one song moving forward</sub><br/>
      <a href="cases/onetake-2-launch-36s/onetake-2-launch.mp4">▶ Film</a> | <a href="cases/onetake-2-launch-36s/README.md">📖 Breakdown</a></td>
    <td width="33%"></td>
    <td width="33%"></td>
  </tr>
  <tr><th colspan="3" align="left">Concept ad</th></tr>
  <tr>
    <td width="33%" align="center"><b>domino</b><br/><img src="assets/cases/domino.gif" width="100%"/><br/>
      <sub>One phone is one pixel: 12,346 phones fall and a picture resolves, 1 → 100×100, one take in 3D</sub><br/>
      <a href="cases/domino-25s/domino.mp4">▶ Film</a> | <a href="cases/domino-25s/README.md">📖 Breakdown</a></td>
    <td width="33%" align="center"><b>overlap</b><br/><img src="assets/cases/overlap.gif" width="100%"/><br/>
      <sub>Two print passes slide into register — and an & appears that was hidden in both</sub><br/>
      <a href="cases/overlap-15s/overlap.mp4">▶ Film</a> | <a href="cases/overlap-15s/README.md">📖 Breakdown</a></td>
    <td width="33%" align="center"><b>infra</b><br/><img src="assets/cases/infra.gif" width="100%"/><br/>
      <sub>Every image starts as heat: a thermal field resolves block by block and cools into the photo</sub><br/>
      <a href="cases/infra-25s/infra.mp4">▶ Film</a> | <a href="cases/infra-25s/README.md">📖 Breakdown</a></td>
  </tr>
  <tr><th colspan="3" align="left">Launch film</th></tr>
  <tr>
    <td width="33%" align="center"><b>onetake launch</b><br/><img src="assets/cases/onetake-launch.gif" width="100%"/><br/>
      <sub>Three prompts, three films, one take — each prompt visibly becomes its film</sub><br/>
      <a href="cases/onetake-launch-30s/onetake-launch.mp4">▶ Film</a> | <a href="cases/onetake-launch-30s/README.md">📖 Breakdown</a></td>
    <td width="33%" align="center"><b>one-dot</b><br/><img src="assets/cases/one-dot.gif" width="100%"/><br/>
      <sub>One dot is the whole film: caret → menu → loading ring → spring curve → the dot on the i</sub><br/>
      <a href="cases/one-dot-15s/one-dot.mp4">▶ Film</a> | <a href="cases/one-dot-15s/README.md">📖 Breakdown</a></td>
    <td width="33%" align="center"><b>pith</b><br/><img src="assets/cases/pith.gif" width="100%"/><br/>
      <sub>The window grows out of one phosphor pixel: 440× → 0.52× in one move</sub><br/>
      <a href="cases/pith-21s/pith.mp4">▶ Film</a> | <a href="cases/pith-21s/README.md">📖 Breakdown</a></td>
  </tr>
  <tr><th colspan="3" align="left">App promo</th></tr>
  <tr>
    <td width="33%" align="center"><b>knockon</b><br/><img src="assets/cases/knockon.gif" width="100%"/><br/>
      <sub>A chain reaction: every beat is the collision that starts the next</sub><br/>
      <a href="cases/knockon-15s/knockon.mp4">▶ Film</a> | <a href="cases/knockon-15s/README.md">📖 Breakdown</a></td>
    <td width="33%" align="center"><b>clearing</b><br/><img src="assets/cases/clearing.gif" width="100%"/><br/>
      <sub>One zoom from a year to a free half hour — 1× to 300× and back, never a cut</sub><br/>
      <a href="cases/clearing-15s/clearing.mp4">▶ Film</a> | <a href="cases/clearing-15s/README.md">📖 Breakdown</a></td>
    <td width="33%" align="center"><b>ebb</b><br/><img src="assets/cases/ebb.gif" width="100%"/><br/>
      <sub>A field of light carries the take through five places; each flood drains onto the next</sub><br/>
      <a href="cases/ebb-15s/ebb.mp4">▶ Film</a> | <a href="cases/ebb-15s/README.md">📖 Breakdown</a></td>
  </tr>
  <tr><th colspan="3" align="left">Feature demo</th></tr>
  <tr>
    <td width="33%" align="center"><b>skill-demo</b><br/><img src="assets/cases/skill-demo.gif" width="100%"/><br/>
      <sub>An operation demo from nothing: the chosen menu row flies into the input as a chip, and on from there</sub><br/>
      <a href="cases/skill-demo-15s/skill-demo.mp4">▶ Film</a> | <a href="cases/skill-demo-15s/README.md">📖 Breakdown</a></td>
    <td width="33%" align="center"><b>motion-web</b><br/><img src="assets/cases/motion-web.gif" width="100%"/><br/>
      <sub>Where the rhythm rules came from: small UI, big ground, rests, then a burst</sub><br/>
      <a href="cases/motion-web-15s/motion-web.mp4">▶ Film</a> | <a href="cases/motion-web-15s/README.md">📖 Breakdown</a></td>
    <td width="33%" align="center"><b>clawd</b><br/><img src="assets/cases/clawd.gif" width="100%"/><br/>
      <sub>The mascot is the pointer: Clawd clicks, types and drags across a glass macOS desktop with its body, in 3D</sub><br/>
      <a href="cases/clawd-desktop-19s/clawd.mp4">▶ Film</a> | <a href="cases/clawd-desktop-19s/README.md">📖 Breakdown</a></td>
  </tr>
</table>

> one-dot and skill-demo were made when the skill was still called *ohmymotion*; the films show that name.

### How a film is made

1. **Deconstruct the reference in numbers:** how much of it is still, where it cuts, how its moves ease.
2. **Three concepts, pick one.** Each is one sentence about the *picture* — "one dot becomes everything", "one zoom through scale" — not three stories told with the same cards.
3. **A beat sheet for rhythm *and* carry.** Shot lengths vary by ≥ 4×, and every boundary names what survives it.
4. **Compose** one HTML file on the move library. **Render** with motion blur. **Score** the sound from the film's events.
5. **Verify**, then show a human.

### 📦 Installation

```bash
# Claude Code
git clone https://github.com/feitangyuan/onetake.git ~/.claude/skills/onetake
# Codex / other agents that read skills
git clone https://github.com/feitangyuan/onetake.git ~/.agents/skills/onetake
```

Then ask: *"Make a 15 s launch video for my app"*, *"a UI reel for my product from these screenshots"*, *"a feature demo rebuilt from these
screenshots, no screen recording"*, *"my motion video feels like a slideshow — fix it"*.

**Requires** python3 with `playwright` (chromium), `numpy`, `scipy`, `Pillow`, `matplotlib` (`opencv-python` for
reference analysis), `ffmpeg`, `node`. Narration adds `faster-whisper` and Kokoro TTS. Music is royalty-free by default.

| | |
|---|---|
| `SKILL.md` | the protocol and the hard rules each rejected cut taught |
| `lib/motion.js` · `lib/ui_kit.js` | the move library; the UI-rebuild kit |
| `scripts/` | render (motion blur, 4K60), verify (the oracle), probe, stills, reference analysis, footage, narration, sound |
| `gallery/` | one live demo and one six-frame sheet per move |
| `references/` | UI reels, rhythm, carry, composition, camera, sound, 3D, product demos — the method with its numbers |

### License

[PolyForm Noncommercial 1.0.0](LICENSE): free for personal, educational, research and other noncommercial use.
**Commercial use is not permitted.** Need commercial use? [onetake Pro](https://onetakemotion.com) adds a commercial licence plus the films' source.

---

<a name="chinese"></a>
## 中文说明

### 问题：动效是散的

现在大多数 AI 做出来的动效视频，还有大多数模板工具做出来的，都是**散的**。
标题卡、淡出、界面镜头、淡出、功能卡片、淡出、Logo。每一镜单看也许都不错，合起来还是像在翻 PPT。
原因是画面和画面之间没有任何联系，后一个场景只是把前一个**替换**掉了。

### onetake 不一样：每个画面都被"接住"

onetake 把两个画面之间的交接处当成设计的重点。每一个交接处，**都有一个东西活下来，并且看得见地变成下一个画面**：

- 输入框**展开成** App 窗口，窗口再**重排成**手机界面；
- 输入框**压成一条线**，这条线**划过桌面**，**变成**下一条片子的第一根网格线；
- 卡片**长成**整个页面；舞台从角色身上**打开**；镜头**穿过**一张卡片，穿过去就是下一个场景；
- 结尾，所有元素**收拢成**标志。在 onetake 自己的发布片里，是光标一笔**写出**名字；
- 在 2.0 发布片里，发送键**化成一个点**飞走，再**展开成**下一句话，一圈淡淡的光晕在三个 App 之间从一个元素**移到**下一个元素。

**把这一切串起来的是同一个镜头。** 它从不剪断：提前半拍跟着主体走，抢在下一个东西落地前甩过去，像手持一样轻微浮动，东西撞上来时跟着一震；
该停的时候又能完全静止，因为有停顿，动作才落得下来。

### 连贯是量出来的，不是靠感觉

每条片子给人看之前，先过一遍自动验收。`probe.py` 记录每一帧画面上有什么，找出每一个交接处，再判断有没有东西从这边带到那边。
画面互相替换的片子，直接判不合格。

| 片子 | 结果 | 连贯度（carry score） |
|---|---|---|
| 更早的一条发布片 v1：节奏完美，仍然像 PPT | 被否 | **0.00** |
| 同一条片子 v2 | 被否 | **0.40** |
| 同一条片子 v3：每个画面从上一个里长出来 | 通过 | **0.75** |
| onetake 发布片 | 通过 | **0.83** |

同一套验收还会判掉这些问题：镜头长度全都一样、没有静止段落、音频爆音、快动作没有运动模糊、主体出画。

### 为什么看起来像成品

- **复刻的真实界面**：按截图用 HTML 重建产品界面，放在镜头所在的平面上，推到多近都清楚，不需要录屏。
- **实测过的动作**：四十多个动作（弹簧、入场、衔接、碰撞、物理模拟、镜头、流体光场、heat），每个都是时间的纯函数，速度曲线都实测过，不用随手写的缓动。
- **真实运动模糊**：每个运动帧都是快门张开期间的多次采样，在线性光下平均。快动作会拖出残影，而不是一格一格地闪。
- **同一个空间里的声音**：音效按片子里的事件摆放，放在同一个混响里，打点的地方音乐自动让位。
- **结果确定**：跳到任意时间，得到的都是同一帧。草稿 1080p30，成片 4K60。

### 案例

上面的表格里有 13 条用它做的片子，每条都附成片和拆解文档（概念、节拍表、数据、被否掉的版本和原因）。**不包含片子的源代码。**
其中 one-dot 和 skill-demo 做的时候 skill 还叫 *ohmymotion*，画面里是旧名字。

### 一条片子怎么做出来

1. **先把参考片拆成数字**：静止占多少、在哪里剪、动作怎么缓动。
2. **出三个概念，选一个**：每个概念是一句关于画面的话，比如"一个点变成一切""一个镜头穿过所有尺度"，而不是同一套卡片换三种讲法。
3. **写节拍表，节奏和衔接都要写**：镜头长短相差 4 倍以上，每个交接处都写明是什么东西活下来。
4. **合成、渲染、配音**：在动作库上写一个 HTML 文件，带运动模糊渲染，按片子里的事件配声音。
5. **过验收，再给人看。**

### 安装

```bash
# Claude Code
git clone https://github.com/feitangyuan/onetake.git ~/.claude/skills/onetake
# Codex 等读取 skills 的 Agent
git clone https://github.com/feitangyuan/onetake.git ~/.agents/skills/onetake
```

然后直接说：「给我的 App 做个 15 秒发布视频」「用这几张截图给我的产品做一条 UI reel」「按这几张截图复刻界面做功能演示，不录屏」「我的动效视频像 PPT，帮我改」。

**依赖**：python3（`playwright` + chromium、`numpy`、`scipy`、`Pillow`、`matplotlib`，分析参考片需要 `opencv-python`）、`ffmpeg`、`node`。
配音需要 `faster-whisper` 和 Kokoro TTS。音乐默认用免版权曲库。

### 许可证

[PolyForm Noncommercial 1.0.0](LICENSE)：个人、学习、研究等**非商业用途免费使用，不允许商用**。需要商用请看 [onetake Pro](https://onetakemotion.com)：商业授权，加片子的完整源码。
