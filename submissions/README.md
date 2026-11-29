# 提交格式

一个目录一次尝试，PR 提交。别改别人的目录。

```
submissions/
  000-baseline/
  001-gpt5-pillow/
  002-claude-svg/
  ...
```

编号递增，后面接方法或模型名，小写、短横线。

## 目录里放什么

| 文件 | 必需 | 说明 |
|---|---|---|
| `dog_swing.gif` | 是 | 产物本体，能直接打开 |
| `meta.json` | 是 | 下面有模板 |
| `prompt.md` | 建议 | 你**实际**用的提示词原文。不要事后美化 |
| `make_*.py` / `*.jsx` / `*.html` | 建议 | 生成它的脚本，别人能复现 |
| `frames/` | 可选 | PNG 帧序列（GIF 发毛时用来看真身） |
| `README.md` | 可选 | 你这一版的思路、试错记录、卡在哪 |

## meta.json

```json
{
  "id": "001",
  "method": "gpt-5 + Pillow 脚本",
  "model": "gpt-5",
  "date": "2026-11-30",
  "wall_time": "6m12s",
  "attempts": 4,
  "self_verdict": "待判",
  "human_verdict": "pending",
  "note": "第 3 次改粗描边后缩 100×86 才勉强能看"
}
```

- `human_verdict` 只有三个值：`pending` / `pass` / `fail`。判分的人填，提交者不要自己填 `pass`。
- `self_verdict` 随便写，自评不是判定。

## 判之前先自查格式

```
python tools/check_format.py submissions/001-gpt5-pillow/dog_swing.gif
```

它只查机器能确定的事：

- 是不是 GIF、能不能打开
- 有没有循环标记（`loop=0`）
- 每帧尺寸是否一致、是否等于帧数 × 尺寸能对上
- 首尾帧是否相同或足够接近（循环接缝）
- 有没有透明通道
- 总时长是否在 2～3 秒

**它不判断像不像，也不给分数。** 输出是一串「是/否」，最后一行 `FORMAT OK` 或 `FORMAT SUSPECT`。`SUSPECT` 不代表画得不好，只代表格式细节有问题，先修格式再送人看。

## PR 里写什么

- 一句话：你用了什么方法
- 一张 100×86 的预览图（`preview100.png`），省得判分的人自己缩
- 你卡在哪（这句话对下一个人最有用）
