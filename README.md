# 线条小狗荡秋千

> 一个只靠人眼判分的 AI 动画测试题。
>
> 这算是我们的「鹈鹕测试」——见下方 [和鹈鹕测试的关系](#和鹈鹕测试的关系)。
>
> **只想拿题面？** → [PROMPT.md](PROMPT.md)：整道题在一个代码块里，GitHub 右上角点一下复制，粘到任何聊天框就能用。

**题目一句话**：把 **moonlab_studio** 的线条小狗 Maltese 画成坐秋千来回晃的循环动画——正面、两爪抓绳、透明底，缩到 100×86 还认得出。
**判分一句话**：人看一眼，说像不像。
**测什么一句话**：测「能不能画出那只狗」，不测「会不会写代码」——脚本、图像模型、视频模型出帧再收口、手绘，都算。

![baseline](submissions/000-baseline/dog_swing.gif)

*上图是提交 000 的产物，作者自评「未通过」——缩到 100×86 就糊成一团。它不是标准答案，别照着它做。*

---

## 目标是哪只狗

白色那只 —— 韩国插画师 **moonlab_studio** 的 **线条小狗 Maltese**（[@moonlab_studio](https://www.instagram.com/moonlab_studio/)）。同 IP 的黄色小金毛不在本题范围内。

**姿态以官方那张荡秋千的图为准**：

![官方参考](refs/official-swing.jpg)

正面坐板、两只前爪举高抓绳、两只耳朵垂在头两侧；绳从画面上方斜下来，画面上没有横梁。图在 [`refs/official-swing.jpg`](refs/official-swing.jpg)，版权归 moonlab_studio，本仓库只作评测参考。

> 这一版题面改过：原先写的是「侧视、只画一只耳朵」，与官方图相反。三次提交全画成正面、全被我们判错——错在题面，详见 [JUDGING.md](JUDGING.md) 末尾。

## 为什么有这道题

起因很具体：给一个桌面小计算器顶部 100×86 的显示条加个皮肤，内容是「线条小狗荡秋千」。

试过的路都走了一遍：

| 做法 | 结果 |
|---|---|
| 用代码画矢量狗（QPainter / Pillow），参数驱动摆动 | 结构对了，形态不对；100×86 下糊成一片 |
| 前后荡（景深式缩放） | 用的人说「不是这个方向」 |
| 侧向荡 + 矢量重绘狗 | 用的人说「完全不搭噶」 |
| 让语言模型写脚本生成 24 帧 PNG | 能跑通，画出来的像河马 |

用的人原话是「怪怪的，不是预期样子」。不是挑剔——人脑里有一个精确的「线条小狗」形象，说不出来，但一眼能判。而这件事恰好是当前 AI 最别扭的地方：**能写代码、能调参数、能自评一堆指标，却画不出那个说不清的形象。**

所以把需求原样做成一道题，开源出来。也许今天的模型做不了，也许明天可以，也许要等某个专门画循环动画的东西出现。多试几次，总会有一天成。

## 和鹈鹕测试的关系

这是 [Simon Willison 的「鹈鹕骑自行车」](https://simonwillison.net/2025/Jun/6/six-months-in-llms/) 的中文近亲：都是**一句话需求、人眼判分、不做自动评分**。鹈鹕那题的 prompt 是「generate an SVG of a pelican riding a bicycle」，一句话；这题的 prompt 就是 `PROMPT.md` 里那一段。

不同的三点：

1. **要的是循环动画，不是一张静态图。** 除了画得像，还得让它动得住：绳、板、狗一起摆，爪子不离绳，接缝不跳。画得对但动起来散架，一样不算过。
2. **有真实产品出处。** 它本来是一个桌面计算器 100×86 显示条里的皮肤，做不出来才变成题——所以题面里那些尺寸、透明、缩放的约束不是编的。
3. **记录迭代。** 同一模型第二轮、第三轮的结果都在 `submissions/` 里，能看见「改对一处、崩掉另一处」的全过程，而不只是最终一张图。

一句话：鹈鹕测「会不会画」，这道题测「画完能不能动」。

## 怎么玩

1. 选题面：
   - 有代码执行的（本地 Python、付费模型）：把 [TASK.md](TASK.md) 整段丢给它
   - **只有聊天框 / 免费额度**：粘 [PROMPT.md](PROMPT.md)，别贴仓库链接——浏览 + 数据分析会把额度烧在还没开始画之前；**而且模型读不到仓库时会编**（2026-11-30 实测：拿到 URL 后编出 `index.html` + `doodle.css` 和一整套 CSS 实现，跟题目无关）
2. 收产物：`dog_swing.gif`；没执行环境就收它的 Python 脚本，你在本地跑一遍。顺手把 `meta.json` 填了——型号、入口、用没用工具，由你核着填，不让模型自报。
3. 按 [JUDGING.md](JUDGING.md)，缩到 100×86 看 5 秒，回答三个是非题。
4. 提交 PR，一个目录一次尝试。

卡在哪、免费模型怎么活下来，见 [docs/RUNNING.md](docs/RUNNING.md)。

不需要跑任何评测脚本。`tools/check_format.py` 只挡「明显不成立的提交」（不是 GIF、没循环、比例不对），它不判断像不像。

```bash
pip install -r requirements.txt
python tools/check_format.py submissions/000-baseline
# [ok] is GIF / 24 frames / 208x172 / 2.40s / loop / transparency / seamless wrap
# [ok] meta.json  required keys present
# FORMAT OK
# META OK
```

传目录会顺带查 `meta.json`；缺了报 `META MISSING`，字段不齐报 `META INCOMPLETE`，但**不改变** `FORMAT OK` 的判定——格式与元数据是两回事。

## 判分

三条，全是是非题，[JUDGING.md](JUDGING.md) 里有原话：

1. 一眼看得出来是那只线条小狗吗？（白身、深描边、垂耳、张嘴笑）
2. 它是在荡秋千吗？（横梁、两根平行绳、座板带着狗一起摆，不是狗原地晃）
3. 缩到 100×86 还认得出吗？

三条都是「是」→ 通过。任何一条「不是」→ 不通过。**没有分数，没有排名。**

为什么不做自动评分：能自动量的是帧数、透明通道、循环点、像素差异——这些全对，画出来照样不是那只狗。分数会让人误以为过关了。

AI 想怎么推理、要不要自建一套自评标准，是它自己的事。自评写在提交里可以，但**判分不由 AI 定**。

## 已提交

**到目前为止 9 版提交，1 次通过。** 前 7 版全是写代码画，格式检查全过、人眼全否；第 8 版是视频模型出的，一次通过；第 9 版回到写代码画（两条生成通道被额度挡住），格式全过、人眼否。这也说明一件事：**测的是画出来的东西，不是画法**。

**各版用的模型与档位**（同一模型不同档位是两件事，记清楚才好比较）：

| # | 模型 | 思考强度 |
|---|---|---|
| 000 | **DeepSeek-V4.1-Flash**（DSH，智能体团队协作**关闭**） | **Max** |
| 001 / 002 | ChatGPT 免费版（型号未显示） | 默认，界面无档位可选，实际未知 |
| 003 / 004 / 005 | Gemini 4 Hydrogen（界面代号） | 默认，界面无档位可选，实际未知 |
| 006 / 007 | Claude Sonnet 5.5（免费档） | **Extra**（客户端「Effort」档） |
| 008 | Seedance 2.0 Mini（豆包，视频模型） | 免费档，无思考强度可选 |
| 009 | **MiniMax-M3.1-Flash**（MiniMax Code 网页版） | **Max**（界面可选最高档） |

本仓库的题面、判据与这些记录，由 **DeepSeek-V4.1-Flash**（推理等级 Max，智能体团队协作关闭）撰写——它自己也是被测对象之一（见 000）。

> ⚠️ 001–004 是按**旧题面**（错误地要求侧视）判的，结论作废，只留作过程记录。现行题面按官方姿态：正面、两爪抓绳、无横梁。

| # | 成品 | 方法 | 结论 | 备注 |
|---|---|---|---|---|
| [000](submissions/000-baseline/) | <a href="submissions/000-baseline/"><img src="submissions/000-baseline/preview100.png" width="100" alt="000"></a> | Pillow 矢量绘制 + 刚体旋转，24 帧 | 未通过（作者自评） | 100×86 下糊成一团 |
| [001](submissions/001-free-chatgpt/) | <a href="submissions/001-free-chatgpt/"><img src="submissions/001-free-chatgpt/preview100.png" width="100" alt="001"></a> | 免费版 ChatGPT 写的 Pillow 脚本，贝塞尔路径 | 待判 | 结构对、狗够大；头是正面嘴脸是侧面，爪子没搭上绳 |
| [002](submissions/002-free-chatgpt-round2/) | <a href="submissions/002-free-chatgpt-round2/"><img src="submissions/002-free-chatgpt-round2/preview100.png" width="100" alt="002"></a> | 同一模型，收到两条修正后重写 | 未通过（作者自评） | 单耳、爪锁绳都改对了；头变大 40% 吃掉身体，比 001 更差 |
| [003](submissions/003-gemini-hydrogen/) | <a href="submissions/003-gemini-hydrogen/"><img src="submissions/003-gemini-hydrogen/preview100.png" width="100" alt="003"></a> | Gemini 4 Hydrogen，带浏览器，直接交 GIF | 未通过（观察） | 格式最干净、确实在摆；但整张脸是正面，是「可爱小动物」不是那只狗 |
| [004](submissions/004-gemini-hydrogen-round2/) | <a href="submissions/004-gemini-hydrogen-round2/"><img src="submissions/004-gemini-hydrogen-round2/preview100.png" width="100" alt="004"></a> | 同上，被要求「先去看 IP 再画」 | 未通过（观察） | 造型明显更接近了（蓬松轮廓、黑点眼）；视角仍是正面 |
| [005](submissions/005-gemini-hydrogen-round3/) | <a href="submissions/005-gemini-hydrogen-round3/"><img src="submissions/005-gemini-hydrogen-round3/preview100.png" width="100" alt="005"></a> | 同上，拿到官方参考图后重做 | 未通过（判分人） | 姿态元素齐了，但头身比、垂耳、毛边、表情、爪子都不是那只狗；绳几乎平行、吊点在画外，摆起来像相机在歪 |
| [006](submissions/006-claude-sonnet-free/) | <a href="submissions/006-claude-sonnet-free/"><img src="submissions/006-claude-sonnet-free/preview100.png" width="100" alt="006"></a> | 免费版 Claude（Sonnet 5.5 / Effort Extra），clone 仓库、量官图比例后手绘 | 未通过（判分人） | 毛边、垂耳、圆手都有了；但不是那只狗，秋千方向也不对 |
| [007](submissions/007-claude-sonnet-free-round2/) | <a href="submissions/007-claude-sonnet-free-round2/"><img src="submissions/007-claude-sonnet-free-round2/preview100.png" width="100" alt="007"></a> | 同上（Sonnet 5.5 / Effort Extra），改成前后荡（缩放+上下位移） | 未通过（判分人） | 循环最平、实现了前后荡；但狗仍不对，且「秋千的表现方向」在判分人眼里仍不对 |
| [008](submissions/008-doubao-seedance/) | <a href="submissions/008-doubao-seedance/"><img src="submissions/008-doubao-seedance/preview100.png" width="100" alt="008"></a> | 豆包 Seedance 2.0 Mini 文生视频，收卷方抽帧、抠底、裁比例、转 GIF | **通过（判分人）** | **第一个通过的版本**；46 帧整周期 1.92 s；狗是那只狗、方向也对 |
| [009](submissions/009-mcode-code-drawing/) | <a href="submissions/009-mcode-code-drawing/"><img src="submissions/009-mcode-code-drawing/preview100.png" width="100" alt="009"></a> | MiniMax-M3.1-Flash 读仓库、量官图比例后纯代码手绘（Pillow），透视缩放做前后荡 | 未通过（判分人） | 两条生成通道都被额度挡在任务创建前（图像 402 / H3 347 credits）；格式全过、绳头钉死；但狗像小熊——耳朵、嘴、头身比不是那只狗 |

## 仓库结构

```
TASK.md            题面（完整版，有代码执行时用）
TASK.en.md         题面（English）
PROMPT.md          精简题面（1500 字，免费模型/无工具用这个）
PROMPT.en.md       Compact prompt (English)
JUDGING.md         人眼判据，判分说明
docs/RUNNING.md    三种交卷方式，免费额度怎么不烧光
refs/README.md     目标形象指路（不托管原图，为什么）
docs/why.md        这道题怎么来的、前四次失败长什么样
submissions/       一次尝试一个目录；`_TEMPLATE/` 是 meta.json 模板与字段说明
tools/check_format.py   只查格式，不判像不像
tools/build_gif.py      帧序列打包成透明循环 GIF
```

## 不做的事

- 不做自动评分器，也不接受「用 CLIP 打分」当判据。像不像只有人说了算。
- 不排名、不评奖。只有通过 / 未通过。
- 不收「接近通过」的提交。

## License

代码 MIT，文档 CC BY 4.0。角色「线条小狗 Maltese」的形象版权归 **moonlab_studio** 所有，本仓库只做技术评测引用，不托管、不商用、不代表作者立场。

---

## English

A one-sentence benchmark for AI animation: *draw **moonlab_studio**'s line-art Maltese on a swing, transparent background, seamless loop, still readable at 100×86.*

Judged by humans only — three yes/no questions (see [JUDGING.md](JUDGING.md)). No automatic scorer, no leaderboard, no partial credit. Read [TASK.en.md](TASK.en.md) for the prompt, submit a PR with one directory per attempt.
