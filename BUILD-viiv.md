# viiv 本机构建说明（Windows）

viiv 是 herdr-app 的 fork：底层沿用 herdr-core + GPUI，UI 皮与文案自己维护。
本文件只记录**这台机器**跑通构建所需的东西，官方文档见 `README.md` / `AGENTS.md`。

## 一次性环境

| 组件 | 版本 | 位置 |
|---|---|---|
| Rust | 1.100.0 | rustup 默认 |
| Zig | **0.16.0** | `C:\Users\Administrator\bin\zig-x86_64-windows-0.16.0\zig.exe` |
| libclang | LLVM 22.1.7 | `C:\Program Files\LLVM\bin` |
| Bun | 1.4.5 | PATH |
| just | 1.59.0 | `C:\Users\Administrator\bin\just.exe` |

构建前必须导出（build.rs 用 `ZIG` 环境变量找 zig，bindgen 用 `LIBCLANG_PATH`）：

```bash
export ZIG="C:/Users/Administrator/bin/zig-x86_64-windows-0.16.0/zig.exe"
export LIBCLANG_PATH="C:/Program Files/LLVM/bin"
```

## 构建

```bash
cd /d/viiv
cargo build --locked            # debug
cargo build --release --locked  # 日常用
```

产物：`target/debug/herdr-app.exe` / `target/release/herdr-app.exe`。

## 网络坑（Zig 依赖源被墙）

`ghostty-sys` 的 build.rs 会调 `zig build` 编译 libghostty-vt，Zig 自带的包管理器**不读系统代理**，
直连 `github.com` / `codeberg.org` / `deps.files.ghostty.org` 会报：

- `invalid HTTP response: HttpConnectionClosing`
- `bad HTTP response code: '400 Bad Request'`

绕法（已做过一次，缓存命中后不用再做）：

1. 起本地静态服务器：`python -m http.server 8899 --bind 127.0.0.1`（工作目录放依赖包）
2. 用 curl（走代理）把报错的 URL 全下下来，放进该目录
3. 把对应 `build.zig.zon` 里的 `.url` 临时改成 `http://127.0.0.1:8899/<文件名>`
4. `zig build --fetch` 跑到不再报错
5. `git checkout` 恢复 `build.zig.zon` 原样 —— 缓存已命中，恢复后不会再下载

Zig 全局缓存：`C:\Users\Administrator\AppData\Local\zig\p\`。

## 子模块改动（vendor/ghostty，本地未提交）

`vendor/ghostty/build.zig.zon` 里 `iterm2_themes` 从远程 tgz 改成了本地 path 依赖：

```
.iterm2_themes = .{ .path = "./pkg/iterm2-themes" },
```

原因：官方 tgz（`deps.files.ghostty.org/...themes...tgz`）无论怎么下，Zig 的 tar 解析器都报
`unable to unpack tarball to temporary directory: TarHeader`（包本身完好，GNU tar / Python 都能解）。
主题文件只在打包 Ghostty 资源时用，编译 libghostty-vt 不需要，所以直接给个空目录
`vendor/ghostty/pkg/iterm2-themes/ghostty/`。

**注意**：这是子模块内的改动，主仓库只记录子模块 commit，所以主仓库状态里 `vendor/ghostty`
永远是 `modified content`。重新 clone 本 fork 时需要重做这一步。

## 运行时依赖

herdr-core（`hc`）不在本仓库里，单独装：

```bash
# 官方安装器（本机缺 C:\Windows\System32\tar.exe，脚本会失败，需手动装）
# 手动：https://releases.herdr.dev/core/latest.json 拿 windows-x86_64 的 url + sha256
# 解压到 %LOCALAPPDATA%\Programs\herdr-core，复制 herdr-core.exe 为 hc.exe，加进用户 PATH
```

当前版本：0.1.23。

## viiv 的定制点

| 文件 | 改了什么 |
|---|---|
| `defaults/mods/**/main.js` | 界面文案汉化（188 处），由 `scripts/i18n-zh.py` 生成 |
| `defaults/frame/**/main.js` | 欢迎页/设置页文案汉化 + 品牌 viiv |
| `defaults/themes/viiv-black.json` | 纯黑主题 |
| `src/settings.rs` | `DEFAULT_DARK = "viiv-black"`，shipped 主题表加一项 |
| `src/main.rs` / `src/setup.rs` / `src/window.rs` | 窗口标题、空状态、更新提示中文化 |

改完界面文案后重新 `cargo build` 即可（`build.rs` 会把 `defaults/` 重新 embed 进二进制）。

## 已知未汉化

- `src/setup.rs`：herdr-core 安装/更新引导窗口（core 已装时看不到）
- Rust 层的部分错误提示
- 侧栏 "Agent" 标题（字典里就是保留英文）
