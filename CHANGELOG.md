# Release notes

<!-- do not remove -->

## 0.0.8

### New Features

- Allow .qmd files and render scripts to import sibling _*.py helpers ([#31](https://github.com/AnswerDotAI/octavo/pull/31)), thanks to [@jph00](https://github.com/jph00)


## 0.0.7

### New Features

- Require docstring and frontmatter for auto-published modules; switch HTML/XML rendering to FT/E ([#30](https://github.com/AnswerDotAI/octavo/pull/30)), thanks to [@jph00](https://github.com/jph00)


## 0.0.6

### New Features

- Switch Octavo prose styling from Typrose to AnswerUI ([#29](https://github.com/AnswerDotAI/octavo/pull/29)), thanks to [@jph00](https://github.com/jph00)


## 0.0.5

### New Features

- Add Python API rendering, symbol linking, llms.txt, GitHub Pages setup, qmd execution, render scripts, nested sections, and highlighters ([#28](https://github.com/AnswerDotAI/octavo/issues/28))
- Give folder index pages their folder's address in RSS feeds ([#26](https://github.com/AnswerDotAI/octavo/pull/26)), thanks to [@RensDimmendaal](https://github.com/RensDimmendaal)
- Show the first paragraph on listing items without a description ([#25](https://github.com/AnswerDotAI/octavo/pull/25)), thanks to [@RensDimmendaal](https://github.com/RensDimmendaal)
- Show margin notes beside the text ([#24](https://github.com/AnswerDotAI/octavo/pull/24)), thanks to [@RensDimmendaal](https://github.com/RensDimmendaal)
- Migration prompt notes ([#23](https://github.com/AnswerDotAI/octavo/pull/23)), thanks to [@RensDimmendaal](https://github.com/RensDimmendaal)
- Alias trailing slash ([#22](https://github.com/AnswerDotAI/octavo/pull/22)), thanks to [@RensDimmendaal](https://github.com/RensDimmendaal)
- Render `--`, `---` and `...` as dashes and an ellipsis ([#21](https://github.com/AnswerDotAI/octavo/pull/21)), thanks to [@RensDimmendaal](https://github.com/RensDimmendaal)
- Add site-wide default preview image ([#19](https://github.com/AnswerDotAI/octavo/issues/19))
- Full-article RSS feeds with Quarto's feed settings ([#18](https://github.com/AnswerDotAI/octavo/issues/18))
- automatically set first image as preview if none was set explicitly ([#16](https://github.com/AnswerDotAI/octavo/issues/16))

### Bugs Squashed

- output: asis shows `display_data` tags and drops HTML outputs from the Markdown copy ([#20](https://github.com/AnswerDotAI/octavo/issues/20))
- Render Markdown in page descriptions ([#17](https://github.com/AnswerDotAI/octavo/issues/17))


## 0.0.4

### New Features

- Add Octavo migration ([#15](https://github.com/AnswerDotAI/octavo/pull/15)), thanks to [@RensDimmendaal](https://github.com/RensDimmendaal)
- Import msg2md from aihist and support mdhtml 0.1.44 ([#14](https://github.com/AnswerDotAI/octavo/pull/14)), thanks to [@RensDimmendaal](https://github.com/RensDimmendaal)
- add quarto migration helper ([#13](https://github.com/AnswerDotAI/octavo/issues/13))
- Adopt Quarto-style settings names, defaults, and warnings ([#12](https://github.com/AnswerDotAI/octavo/issues/12))
- support page-specific social card images ([#11](https://github.com/AnswerDotAI/octavo/issues/11))


## 0.0.3

### New Features

- support page metadata for social media and search engines ([#9](https://github.com/AnswerDotAI/octavo/issues/9))
- support dollar mode ([#8](https://github.com/AnswerDotAI/octavo/issues/8))
- support custom jsp er page ([#7](https://github.com/AnswerDotAI/octavo/issues/7))
- support robots.txt ([#6](https://github.com/AnswerDotAI/octavo/issues/6))
- support custom sidebar links ([#5](https://github.com/AnswerDotAI/octavo/issues/5))
- derive title from first header if not in meta ([#4](https://github.com/AnswerDotAI/octavo/issues/4))
- support exclude in octavo.yml ([#3](https://github.com/AnswerDotAI/octavo/issues/3))
- support other lang codefences ([#2](https://github.com/AnswerDotAI/octavo/issues/2))


## 0.0.2

- rename pypi project name to aai-octavo

## 0.0.1

- first release
