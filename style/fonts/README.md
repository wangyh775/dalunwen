# 字体资源与许可证

本仓库当前不内置字体二进制。预览采用 TeX Live 的 Fandol 中文字体集和 TeX Gyre Termes；本地、CI 默认一致。正式交付使用依法安装的 Times New Roman、SimSun、SimHei、KaiTi、FangSong，缺失则失败。商业字体不上传至公开仓库，不从 Windows 字体目录复制后分发，不使用未经授权的在线下载。

`manifest.json` 记录字体来源与模式。未来确需内置可再分发的字体，须核验具体版本的许可证，保存原许可证、来源 URL 和 SHA-256，并登记 vendored 条目（path、license、source、sha256）；仓库检查验证文件与登记一致，但不代替人工授权审核。

`local/` 是本地授权文件存放区，Git 忽略；其中的字体不会自动安装，须通过本地系统/TeX 环境依法安装。开放字体也优先由 TeX Live 安装，而不是重复提交大文件。
