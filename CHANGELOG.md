# Release notes

<!-- do not remove -->

## 0.1.3

### New Features

- Add organization drive listing, per-drive change feeds, multi-drive file search, and local `Files.du` ([#12](https://github.com/AnswerDotAI/solvedrive/pull/12)), thanks to [@jph00](https://github.com/jph00)


## 0.1.2

### New Features

- Paginate Drive list, search, and permissions via `op.pages()` and migrate to `fastship` ([#11](https://github.com/AnswerDotAI/solvedrive/pull/11)), thanks to [@jph00](https://github.com/jph00)


## 0.1.1

### New Features

- Add File.replace, fix mutator returns, and update skill docs ([#10](https://github.com/AnswerDotAI/solvedrive/issues/10))
- Remove scopes ([#9](https://github.com/AnswerDotAI/solvedrive/pull/9)), thanks to [@ncoop57](https://github.com/ncoop57)
- Replace batched `Files` operations with `parallel_async`; declare `fastaudit_import_allow` ([#6](https://github.com/AnswerDotAI/solvedrive/pull/6)), thanks to [@ncoop57](https://github.com/ncoop57)
- Drop the OAuth functions from `allow`; fastgws applies it at definition ([#5](https://github.com/AnswerDotAI/solvedrive/pull/5)), thanks to [@ncoop57](https://github.com/ncoop57)
- Enable rename/move/copy by default ([#3](https://github.com/AnswerDotAI/solvedrive/pull/3)), thanks to [@ncoop57](https://github.com/ncoop57)
- Refactor GDrive to accept creds directly via fastgws auth ([#2](https://github.com/AnswerDotAI/solvedrive/pull/2)), thanks to [@ncoop57](https://github.com/ncoop57)

### Bugs Squashed

- Remove fastspec dependency and update API param to raw_ ([#4](https://github.com/AnswerDotAI/solvedrive/pull/4)), thanks to [@ncoop57](https://github.com/ncoop57)


## 0.1.0

### New Features

- Add shared drive support: GDrive, Drive, and Drives ([#1](https://github.com/AnswerDotAI/solvedrive/pull/1)), thanks to [@ncoop57](https://github.com/ncoop57)


## 0.0.1

- Initial MVP
