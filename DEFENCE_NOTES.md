# Presentation Notes — Software Reliability Lab

These notes are for preparing a clear, technically accurate explanation. They are not a script to memorise word-for-word.

## 60-second explanation (English)

> I developed Software Reliability Lab as a personal software-engineering study. It is a lightweight Python static-analysis prototype built on the standard AST parser. It checks four narrowly defined patterns: mutable function defaults, bare exception handlers, direct dynamic execution, and selected subprocess calls with shell enabled. I tested the rules on a small labelled benchmark and compared them with Ruff and Bandit. I also scanned three public Python repositories at fixed commits and recorded a reproducible CI workflow. The synthetic benchmark confirms behaviour on its selected examples, but it does not measure general real-world accuracy. The repository scans are descriptive, and independent adjudication is still pending. The main value of the project is the complete engineering process: defining rules, testing positive and negative cases, comparing tools, recording reproducible evidence, and stating limitations honestly.

## 60-second explanation (Russian)

> Я разработал Software Reliability Lab как личный инженерный проект в области разработки программного обеспечения. Это облегчённый прототип статического анализа Python-кода, использующий стандартный модуль AST. Он проверяет четыре узко определённых шаблона: изменяемые значения аргументов по умолчанию, обработчики исключений без типа, прямые вызовы динамического исполнения и отдельные вызовы subprocess с включённым shell. Я проверил правила на небольшом размеченном наборе тестов и сравнил результаты с Ruff и Bandit. Кроме того, я выполнил сканирование трёх публичных Python-репозиториев на зафиксированных версиях и настроил воспроизводимый CI-процесс. Синтетический тест подтверждает поведение только на выбранных примерах и не измеряет общую точность на реальном коде. Результаты сканирования репозиториев носят описательный характер; независимая экспертная проверка ещё не завершена. Главная ценность проекта — полный инженерный процесс: формализация правил, позитивные и негативные тесты, сравнение инструментов, воспроизводимые результаты и корректное описание ограничений.

## Likely committee questions

### 1. Why build this when Ruff and Bandit already exist?

The purpose is not to replace established tools. The prototype is a focused learning and engineering exercise: implementing transparent AST rules, defining their scope, testing them, and comparing their behaviour with established tools. The comparison also makes gaps and differences visible.

### 2. Do the F1 scores of 1.000 mean the tool is 100% accurate?

No. The controlled dataset contains only 32 hand-authored cases, with four positive and four negative cases per rule. The scores describe those selected examples only. They cannot be generalised to arbitrary repositories.

### 3. Did the scan discover three vulnerabilities in Flask?

No. It reported three candidate syntax matches. Two involve dynamic execution in application/configuration contexts; their risk depends on how the relevant configuration or script is trusted. The bare-except match re-raises the current exception. These observations require contextual review and do not establish vulnerabilities.

### 4. Why were only three repositories scanned?

This is an initial exploratory corpus chosen to test the end-to-end workflow on pinned public projects. It is not a representative sample of Python software. A stronger study would define broader inclusion criteria and a defensible sampling strategy before scanning.

### 5. What does the 30-file AST audit establish?

It establishes only that the bounded AST screen did not identify an in-scope candidate in those 30 selected files, under the implemented alias-resolution scope. It does not prove the absence of false negatives and is not a recall estimate.

### 6. What is the next research step?

Complete blinded independent review of the prepared file-rule sample and candidate findings, report raw agreement and Cohen's kappa where meaningful, preserve disagreements, and then design a rule-specific sample that can support a defensible real-world evaluation.

### 7. Was AI used during development?

Answer transparently: AI-assisted tools supported selected coding and documentation tasks. Explain which parts you personally understand, tested, reproduced, and can demonstrate. Do not imply that every line was written without assistance.

## Claims to avoid

Do not say:
- “The tool is 100% accurate.”
- “The tool outperforms Ruff or Bandit.”
- “Three vulnerabilities were found in Flask.”
- “The project has been peer-reviewed.”
- “The unflagged-file audit proves there are no false negatives.”

Prefer:
- “The prototype achieved the reported results on a 32-case controlled micro-benchmark.”
- “The real-repository scan is exploratory and descriptive.”
- “The three Flask outputs are candidate syntax matches pending independent adjudication.”
- “The AST audit is bounded by its alias-resolution scope.”
