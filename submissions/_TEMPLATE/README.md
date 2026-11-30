# meta.json 怎么写

复制这份目录里的 `meta.json` 到自己那一版目录，改掉值。**没有的写 `unknown` / `null` / `[]`，不要编。**

## 谁填哪几个字段

模型不知道自己的准确版本，也不该由它给自己记档。所以分成两类：

| 字段 | 谁填 | 说明 |
|---|---|---|
| `model_claimed` | 模型 | 它自己说的型号与版本，**原话照抄**；它没说就 `null` |
| `model` | 收卷的人 | 你核到的名称与档位（界面显示名 / API `model` 参数 / 账号档位）；核不到写 `unknown` |
| `channel` | 收卷的人 | 见下表 |
| `tools` | 收卷的人 | 见下表 |
| `reconstructed` | 收卷的人 | 代码是不是原样，见下表 |
| `reconstruction_note` | 收卷的人 | `reconstructed` 不是 `none` 时写清补了什么、改了什么 |

其余（`id` / `method` / `attempts` / `self_verdict` / `human_verdict` / `note`）照旧。

## 取值

`channel`：

- `free-web` —— 免费网页/客户端
- `paid-web` —— 付费网页/客户端
- `api` —— 直接调 API
- `relay` —— 第三方中转
- `local` —— 本地模型或本仓库基线

`tools`（数组，能确认才写）：

- `code-exec` —— 它自己跑过代码（沙箱/分析器/本地）
- `no-code-exec` —— 只输出代码，由人在本地跑
- `web-browse` —— 联网浏览过
- `remote-browser` —— 用了厂商的远程浏览器一类工具
- `saw-reference-image` —— 看到过 `refs/official-swing.jpg`

`reconstructed`：

- `none` —— 产物与代码都是原样，没补没改
- `partial` —— 有人补过/改过（粘贴截断、占位替换、改路径等），在 `reconstruction_note` 写清
- `code-not-received` —— 只收到 GIF，没拿到生成代码

## 为什么有这几个字段

- 不记 `channel`，免费版和 API 的差异会被算到「模型能力」头上——实测过：免费版死在前面的浏览与数据分析，不是死在画上。
- 不记 `reconstructed`，补过的版本会被算成模型的成绩——实测过：粘贴把代码截断，狗的身体是拿占位补的。
- `model_claimed` 只作线索。模型自报型号不可靠（不知道自己版本、不同入口同名、会顺着题面编），判定只认 `model`。
