# 发布到 GitHub：1.0.1 新手步骤

本仓库已经发布在：<https://github.com/2akura122/jianghu-pianzi>。

这份教程仍保留在这里，给第一次发布项目的人看，也方便你以后更新版本或复刻一份自己的仓库。推荐用 **GitHub Desktop 图形界面**，不需要会 Git 命令。全程不要把 GitHub 密码、验证码或访问令牌发给任何人，也不要写进仓库文件。

## 发布前先看懂三个名字

| 填在哪里 | 填什么 |
| --- | --- |
| GitHub 仓库名 Repository name | `jianghu-pianzi` |
| 项目中文名 / README 标题 | `江湖骗子` |
| 模型自称 | `半仙` |

GitHub 仓库名只允许 ASCII 字母、数字、点、连字符和下划线，所以不能直接用中文“江湖骗子”。用 `jianghu-pianzi` 后，本仓库地址是：

```text
https://github.com/2akura122/jianghu-pianzi
```

项目中文名仍是“江湖骗子”，模型自称仍是“半仙”。

> 本仓库的 GitHub **About → Description** 简介由项目所有者本人提供，不在此教程中替人拟稿。如果你要复刻自己的版本，也请用你自己的话填写。

## 路线 A：用 GitHub Desktop 发布一个复刻版（推荐）

### 1. 准备账号和软件

1. 打开 <https://github.com/>，注册或登录你的 GitHub 账号。
2. 打开 <https://desktop.github.com/> 下载并安装 **GitHub Desktop**。
3. 启动后选择 **Sign in to GitHub.com**，在浏览器里完成登录。不要把密码告诉别人。

### 2. 选好要上传的文件夹

1. 把 `jianghu-pianzi-1.0.1.zip` 解压到一个你找得到的位置，例如 `D:\GitHub\`。
2. 解压后应得到 `D:\GitHub\江湖骗子\`。打开它，应能直接看到 `SKILL.md`、`README.md`、`LICENSE`、`.gitignore`、`.github`、`古籍` 等文件或文件夹。
3. 不要上传成 `江湖骗子\江湖骗子\SKILL.md` 这种多套一层的结构；应选中包含 `SKILL.md` 的那一层目录。

### 3. 导入并创建本地仓库

1. 在 GitHub Desktop 选择 **File → Add local repository…**。
2. 选择解压出的 `江湖骗子` 文件夹。
3. 如果提示这不是 Git 仓库，点击 **create a repository**。
4. 在创建界面填写：
   - Name：`jianghu-pianzi`
   - Description：留给你自己写；也可以暂空
   - Git ignore：选 **None**（压缩包已经自带 `.gitignore`）
   - License：选 **None**（压缩包已经自带 `LICENSE`）
5. 点击 **Create repository**。
6. 在下方的提交框中写一条提交说明，例如 `Release v1.0.1`，点击 **Commit to main**。

### 4. 发布到 GitHub

1. 点击页面上方的 **Publish repository**。
2. Name 填 `jianghu-pianzi`；如果已经自动填好，确认是 ASCII 的 `jianghu-pianzi`。
3. 通常保持 **Keep this code private** 不勾选，才是公开仓库。是否公开由你决定；本教程按开源发布描述。
4. 点击 **Publish repository**。
5. 等待同步完成，打开 `https://github.com/<你的GitHub用户名>/jianghu-pianzi` 检查：README 能显示，3 个以上文件夹/文档能看到，Actions 里出现 **Tests**。

### 5. 自己填写项目简介

1. 在仓库页面右侧找到 **About**，点击旁边的齿轮。
2. 在 **Description** 里用你自己的话写项目简介。
3. 按你的意愿填写 Topics 或 Website。
4. 点击 **Save changes**。

简介请用你自己的话写；本教程只告诉你在哪里填，不提供现成文案。

### 6. 发布 1.0.1 Release 和压缩包

1. 在仓库右侧找到 **Releases → Create a new release**。
2. 在 **Choose a tag** 输入 `v1.0.1`，选择 **Create new tag on publish**。
3. Release title 可以写：`江湖骗子 1.0.1 正式版`。
4. Describe this release 可以粘贴或链接仓库里的 `CHANGELOG.md`，也可以按你的想法来写。
5. 在 **Attach binaries** 中上传 `jianghu-pianzi-1.0.1.zip`。
6. 点击 **Publish release**。

发布完成后，这个压缩包就会出现在仓库 Releases 页面。

## 路线 B：只用浏览器上传（不装软件）

1. 登录 GitHub，点右上角 **+ → New repository**。
2. Repository name 填 `jianghu-pianzi`；选择 Public；**不要勾选** Add a README、.gitignore、license，因为压缩包里已有。
3. 点 **Create repository**。
4. 在新仓库页面选择 **uploading an existing file**。
5. 打开解压后的 `江湖骗子` 文件夹，选中里面的全部内容（不是外层文件夹），拖到上传区域。
6. 等所有文件显示后，提交说明写 `Release v1.0.1`，点 **Commit changes**。
7. 检查 `.github`、`.gitignore`、`.gitattributes` 是否也上传了。网页上传有时会漏掉隐藏文件；如果 Actions 或忽略规则没有出现，补传对应文件，或改用 GitHub Desktop。
8. 后续 About 简介、Release 和压缩包的填写方式与路线 A 第 5、6 步相同。

## 路线 C：用 GitHub CLI 发布（更新版本时最快）

本仓库就是这样发布的。先安装 Git 与 GitHub CLI，再在浏览器里完成一次登录：

```powershell
winget install --id Git.Git -e --source winget
winget install --id GitHub.cli -e --source winget
```

重新打开终端后：

```powershell
gh auth login
gh auth setup-git
gh auth status
```

`gh auth login` 中选 GitHub.com、HTTPS、用浏览器登录；登录成功后再设置本地提交身份并发仓库：

```powershell
cd "D:\GitHub\江湖骗子"
git init -b main
git config user.name "你的名字或 GitHub 用户名"
git config user.email "你的 GitHub 隐私邮箱"
git add .
git commit -m "Release v1.0.1"
gh repo create jianghu-pianzi --public --source=. --remote=origin --push
```

发布压缩包：

```powershell
gh release create v1.0.1 "D:\GitHub\jianghu-pianzi-1.0.1.zip" `
  --title "江湖骗子 1.0.1 正式版" `
  --notes-file CHANGELOG.md
```

设置 About 简介（把引号内换成你自己的话）：

```powershell
gh repo edit 2akura122/jianghu-pianzi --description "这里写你自己的项目简介"
```

（GitHub 仓库名只能由 ASCII 字符组成，所以本仓库用的是 `jianghu-pianzi`。）

以后更新版本时可以继续使用 `git add`、`git commit`、`git push` 和 `gh release create`。GitHub 官方创建仓库帮助：<https://docs.github.com/zh/repositories/creating-and-managing-repositories/creating-a-new-repository>。

## 发布后自我检查

- [ ] 浏览器能打开 `https://github.com/2akura122/jianghu-pianzi`。
- [ ] 页面上的仓库名是 `jianghu-pianzi`，README 标题是“江湖骗子”。
- [ ] 能在文件列表直接看到 `SKILL.md`，不是只看到外层文件夹。
- [ ] README 里能看到 `LICENSE`、`THIRD_PARTY_NOTICES.md`、`古籍`、`tests` 的链接或目录。
- [ ] 仓库右侧 About 的 Description 已按项目所有者的想法填写。
- [ ] 仓库 **Actions → Tests** 的最近一次运行是绿色对勾；若没有自动运行，进入 **Actions → Tests → Run workflow**。
- [ ] **Releases** 里有 `v1.0.1`，并上传了 `jianghu-pianzi-1.0.1.zip`。
- [ ] 抽查 `古籍/周易.epub` 能下载打开；`THIRD_PARTY_NOTICES.md` 与 `古籍/SHA256SUMS.txt` 已存在。

## 常见问题

### 页面提示仓库名不合法

确认填的是 `jianghu-pianzi`，不是带中文或空格的“江湖骗子 1.0.1”。

### GitHub Desktop 提示不是 Git 仓库

按路线 A 第 3 步点 **create a repository**；不要选择初始化 README 或另加 license，避免与压缩包内文件冲突。

### 上传后 Actions 没有运行

确认 `.github/workflows/ci.yml` 已上传；进入 Actions 标签，确认工作流可用并手动点击 **Run workflow**。如果是刚 fork 或首次推送，工作流可能需要仓库管理员允许后运行。

### 我已经在网页建仓库时勾选了 Add a README

可以在网页选择 **Add file → Upload files** 上传其余文件并合并 README，或者删掉刚建的空仓库重新来；不熟悉冲突处理时建议直接用 GitHub Desktop 路线。

### 发布后可以改项目简介吗？

可以。仓库页面右侧 About 的齿轮、Release 的 Edit 随时可以修改。简介用你自己的文字即可。
