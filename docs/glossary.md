# Словарь

Это главный источник терминов проекта. Код, база, API, админка и документация используют
только эти слова. Новый термин сначала добавляется сюда, потом появляется в коде.

Источник — спецификация (`docs/spec.md`, разделы 2 и 7.3). Если словарь и спецификация
расходятся, прав словарь, а спецификацию нужно поправить.

## Бизнес-термины

Принцип: **один термин — одна вещь.** Бизнес-термины живут в интерфейсе админки, в документации и в разговорах. Технические — в коде, базе и API. Они не смешиваются: в коде нет `syuzhet`, в интерфейсе нет «кластера».

| Термин | Что это |
|

## Бизнес → техника

### Правила именования в коде
- Технические имена — английские: `snake_case` в базе, `PascalCase` в классах, таблицы в единственном числе.
- `cluster` разрешено только внутри модуля `clustering` — для промежуточного результата алгоритма до превращения в `Story`.
- `source` и `news` не используются как имена сущностей нигде.


| Бизнес-термин | Класс | Таблица / поле | API-ресурс |
|---|---|---|---|
| Издание | `Outlet` | `outlet` | `/outlets` |
| Лента | `Feed` | `feed` | `/outlets/{id}/feeds` |
| Оригинал | `Article` | `article` | `/articles` |
| Лид | — | `article.excerpt` | — |
| Перепечатка | — | `article.syndicated_from_id` | — |
| *(нет — внутреннее)* | `ArticleEmbedding` | `article_embedding` | — |
| Сюжет | `Story` | `story` | `/stories` |
| Состав сюжета | `StoryMembership` | `story_article` | `/stories/{id}/articles` |
| Подсказка | `StorySuggestion` (вычисляется) | — | `/stories/{id}/suggestions` |
| Окно приёма | — | `story.intake_closes_at`, `story.intake_policy` | — |
| Сводка (версия) | `StoryRevision` | `story_revision` | `/stories/{id}/revisions` |
| Факты | — | `story_revision.facts_md` | — |
| Утверждение | `Claim` | `claim`, `claim_support` | — |
| Ракурс | `Framing` | `framing` | — |
| Умолчание | `Omission` (вычисляется) | `framing.omitted_claim_ids` | — |
| Устаревшая сводка | — | `story.is_revision_stale` (вычисляется) | фильтр `?stale=true` |
| Публикация | — | `story.editorial_state`, `story.published_revision_id` | `/stories/{id}/publish` |
| Слияние | — | `story.merged_into_id` | `/stories/{id}/merge` |
| *(нет — кэш разбора)* | `ArticleAnalysis` | `article_analysis` | — |
| Покрытие | `Coverage` | `mv_outlet_story` (материализованное представление) | `/coverage` |
| Пузырь | `Bubble` | `bubble_snapshot`, `bubble_member` | `/coverage/map` |
| Сходство изданий | `OutletOverlap` | `outlet_overlap` | — |
| Слепое пятно | `BlindSpot` (вычисляется) | — | `/coverage/blind-spots` |
| Спикер | `Person` | `person`, `person_alias` | `/people` |
| Высказывание | `Statement` | `statement` | — |
| Шкала | `Axis` | `axis` | `/axes` |
| Позиция на шкале | `AxisPosition` | `outlet_axis_position`, `person_axis_position` | — |
| Наблюдение | — | `framing` + `statement` (это и есть наблюдения) | — |
| Профиль издания | `OutletProfile` | `outlet_profile` | `/outlets/{slug}` |
| Профиль спикера | `PersonProfile` | `person_profile` | `/people/{id}` |
| Модель | `LlmProfile` (+ `LlmProvider`) | `llm_profile`, `llm_provider` | `/llm/profiles` |
| Промпт | `PromptTemplate` | `prompt_template` | `/llm/prompts` |
| *(нет — учёт расходов)* | `LlmCall` | `llm_call` | — |
| Прогон | `JobRun` | `job_run` | `/runs` |
| Журнал действий | `AuditEvent` | `audit_event` | — |
