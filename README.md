# 放假指南

[打开放假指南](https://qiuzizhao.github.io/shenzhen-school-calendar/) · [查看 2027 年月历](https://qiuzizhao.github.io/shenzhen-school-calendar/#2027-months)

查看深圳小学和初中的寒暑假、法定假期、调休上班日和假期倒计时。

- 手机首页默认显示北京时间的当月月历，左右滑动翻月，点月份可直接跳转。点「今天」回到当天。
- 点击安排清单中的任意一项，跳到月历对应日期。重叠日期同时标记多项安排。
- 选中日期后，复制地址栏链接即可直接打开这一天的月历。
- 日期按北京时间计算。暑假结束日期未确认时标注「暂定」。具体教学安排以学校通知为准。

## 本地运行

直接打开 [docs/index.html](docs/index.html) 即可使用。样式、插画、交互和日期均内嵌在一个文件中，打开页面无需请求数据接口。也可以在项目目录运行本地服务器。

```sh
python3 -m http.server 8000 --directory docs --bind 127.0.0.1
```

浏览器打开 [本地预览](http://127.0.0.1:8000/)。

## 日期来源与更新

日期依据国务院办公厅放假调休安排及深圳市教育局公布的义务教育阶段校历，取自[公开校历](https://schoolagent.qiuzizhao.com/calendar)。本站为便民查询工具。

GitHub Actions 每天北京时间 05:37 尝试同步。同步脚本仅提取公开日期字段，不执行来源页面的脚本。若数据缺失、日期冲突或上游暂时无法访问，保留上次通过校验的网页。新的学年安排可确认原本暂定的暑假结束日期。

手动更新使用 Python 3.10 或更高版本，无需额外依赖。

```sh
python3 sync_calendar.py
python3 -m unittest -v
```

## 发布

GitHub Pages 发布 `main` 分支的 `/docs` 目录。可以在 Actions 中手动运行 **Calendar update**。公开仓库长期没有活动时，GitHub 可能暂停定时任务，可在 Actions 中重新启用。
