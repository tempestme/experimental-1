# Разведка изданий — сырой отчёт

*Прогон 2026-12-21 00:56 UTC. User-Agent: `NewsStoriesResearch/0.1 (research crawler; low volume)`. Порог текста: 300 символов. Лента считается застрявшей, если самый свежий материал старше 3 дн.*

| Издание | Вердикт | Способ | Ссылок | Свежайший | С главной в источнике | HTTP 200 | Текст ≥300 | Дата | Медиана текста | Полный текст в ленте |
|---|---|---|---|---|---|---|---|---|---|---|
| Медуза | **RSS, всё хорошо** | rss | 30 | 2026-12-20 | 51.0% | 100.0% | 100.0% | 100.0% | 1834 | 85.0% |
| Дождь | **RSS, всё хорошо** | rss | 60 | 2026-12-20 | 53.7% | 100.0% | 100.0% | 100.0% | 743 | 0.0% |
| Euronews (ru) | **RSS, всё хорошо** | rss | 50 | 2026-12-20 | 52.9% | 100.0% | 100.0% | 100.0% | 2128 | 0.0% |
| SVTV | **издание не обновляется** | rss | 30 | 2026-11-10 | 0.0% | 100.0% | 100.0% | 100.0% | 2935 | 95.0% |
| Фонтанка | **RSS, всё хорошо** | rss | 100 | 2026-12-20 | 69.0% | 100.0% | 100.0% | 100.0% | 1855 | 0.0% |
| DOXA | **нужны селекторы** | list | 14 | 2026-12-18 | 16.4% | 100.0% | 100.0% | 100.0% | 6485 | 0.0% |
| Ведомости | **RSS, всё хорошо** | rss | 200 | 2026-12-21 | 2.0% | 100.0% | 100.0% | 100.0% | 1126 | 0.0% |
| Коммерсантъ | **RSS, всё хорошо** | rss | 237 | 2026-12-21 | 3.6% | 100.0% | 100.0% | 100.0% | 1141 | 0.0% |

## Медуза (`meduza`)

- **Вердикт:** RSS, всё хорошо — лента https://meduza.io/rss/all, самый свежий материал 2026-12-20
- ⚠ автор у всех материалов один и тот же («Meduza») — это название издания, а не автор
- **Главная:** 200, ссылок на материалы 51 (свежих за 2 дн.: 32); **robots.txt:** 200, карты сайта: []
- **Способ сбора:** rss https://meduza.io/rss/all; даты 2026-12-19 … 2026-12-20; авторов: 1
- **Что пробовали:**
  - rss `https://meduza.io/rss/all` → 200, items: 30, newest: 2026-12-20, homepage_overlap_pct: 51.0
  - rss `https://meduza.io/rss2/all` → 200, items: 30, newest: 2026-12-20, homepage_overlap_pct: 51.0
  - rss `https://meduza.io/rss/news` → 200, items: 30, newest: 2026-12-20, homepage_overlap_pct: 45.1
- **Кандидаты в правила исключения** (встречено / из них с коротким текстом):
  - `title:\bвидео\b`: 1 / 0

| # | Статус | Текст | Дата (стр.) | Дата (лента) | Автор | Заголовок |
|---|---|---|---|---|---|---|
| 1 | 200 | 1963 | 2026-12-20 | Sun, 20 Dec 2026 21:05:31 | Meduza | [Ле Пен пообещала продолжить поставки оружия в Украину в случае победы ](https://meduza.io/news/2026/12/20/le-pen-poobeschala-prodolzhit-postavki-oruzhiya-v-ukrainu-v-sluchae-pobedy-na-vyborah-no-zayavila-chto-voynu-mozhno-zakonchit-tolko-peregovorami) |
| 2 | 200 | 5459 | 2026-12-20 | Sun, 20 Dec 2026 19:38:32 | Meduza | [Консерваторы освистали Джея Ди Вэнса. Он призвал сторонников "спасти с](https://meduza.io/feature/2026/12/20/molodye-konservatory-osvistali-dzheya-di-vensa-pered-vystupleniem-na-s-ezde-turning-point-iz-za-raskola-v-pravoy-srede) |
| 3 | 200 | 1232 | 2026-12-20 | Sun, 20 Dec 2026 18:49:49 | Meduza | [Летчику и основателю Z-канала «Воевода вещает» заменили оставшийся сро](https://meduza.io/news/2026/12/20/letchiku-i-osnovatelyu-z-kanala-voevoda-veschaet-zamenili-ostavshiysya-srok-na-prinuditelnye-raboty) |
| 4 | 200 | 1521 | 2026-12-20 | Sun, 20 Dec 2026 17:22:42 | Meduza | [Генштаб ВСУ: железнодорожная часть Крымского моста непригодна для испо](https://meduza.io/news/2026/12/20/genshtab-vsu-zayavil-chto-zheleznodorozhnaya-chast-krymskogo-mosta-neprigodna-dlya-ispolzovaniya-posle-novogo-udara) |
| 5 | 200 | 1472 | 2026-12-20 | Sun, 20 Dec 2026 16:52:34 | Meduza | [После пожара в ресторане на Патриарших прудах задержали главу агентств](https://meduza.io/news/2026/12/20/posle-pozhara-v-restorane-na-patriarshih-prudah-zaderzhali-glavu-agentstva-po-organizatsii-prazdnikov) |
| 6 | 200 | 6392 | 2026-12-20 | Sun, 20 Dec 2026 16:36:48 | Meduza | [Пользователи Duolingo жалуются на ИИ-контент и рекламу. Инвесторы пода](https://meduza.io/feature/2026/12/20/polzovateli-duolingo-zhaluyutsya-chto-im-stalo-slozhnee-uchit-yazyk-iz-za-ii-kontenta-reklamy-i-nastoychivyh-predlozheniy-kupit-podpisku) |
| 7 | 200 | 3626 | 2026-12-20 | Sun, 20 Dec 2026 16:11:17 | Meduza | [Разведка США считает, что ко взрывам на заводе в Сербии причастна Росс](https://meduza.io/feature/2026/12/20/razvedka-ssha-schitaet-chto-ko-vzryvam-na-voennom-zavode-v-serbii-prichastna-rossiya-po-informatsii-bloomberg-predpriyatie-bylo-v-spiske-tseley-gru) |
| 8 | 200 | 1152 | 2026-12-20 | Sun, 20 Dec 2026 14:26:29 | Meduza | [В Иране запретили GTA VI](https://meduza.io/news/2026/12/20/v-irane-zapretili-gta-vi) |
| 9 | 200 | 4666 | 2026-12-20 | Sun, 20 Dec 2026 13:37:05 | Meduza | [Война. 1761-й день. Европа начала скрывать от США информацию о планиру](https://meduza.io/feature/2026/12/20/voyna) |
| 10 | 200 | 912 | 2026-12-20 | Sun, 20 Dec 2026 13:24:04 | Meduza | [«Из политики в тюрьму и обратно». Жизнь российской оппозиции последних](https://meduza.io/feature/2026/12/20/iz-politiki-v-tyurmu-i-obratno) |
| 11 | 200 | 7222 | 2026-12-20 | Sun, 20 Dec 2026 11:35:50 | Meduza | [«Градива» — лучший кинодебют года о поездке французских подростков в П](https://meduza.io/feature/2026/12/20/gradiva-luchshiy-kinodebyut-goda-o-poezdke-frantsuzskih-podrostkov-v-pompei) |
| 12 | 200 | 1706 | 2026-12-20 | Sun, 20 Dec 2026 11:32:41 | Meduza | [FT: Зеленский не может назначить посла Украины в США, все кандидаты от](https://meduza.io/news/2026/12/20/ft-zelenskiy-ne-mozhet-naznachit-posla-ukrainy-v-ssha-vse-kandidaty-otkazyvayutsya-ot-etoy-dolzhnosti) |
| 13 | 200 | 1527 | 2026-12-20 | Sun, 20 Dec 2026 09:53:36 | Meduza | [Сербия привлечет международных экспертов для расследования взрывов на ](https://meduza.io/news/2026/12/20/serbiya-privlechet-mezhdunarodnyh-ekspertov-dlya-rassledovaniya-vzryvov-na-zavode-svoyu-pomosch-uzhe-predlozhili-es-velikobritaniya-i-ssha) |
| 14 | 200 | 1069 | 2026-12-20 | Sun, 20 Dec 2026 09:14:04 | Meduza | [ВСУ снова атаковали Крымский мост. Движение поездов остановлено](https://meduza.io/news/2026/12/20/vsu-snova-atakovali-krymskiy-most-dvizhenie-po-nemu-ostanovleno) |
| 15 | 200 | 18167 | 2026-12-20 | Sun, 20 Dec 2026 09:00:06 | Meduza | [Почему возможное возвращение памятника Дзержинскому на Лубянку — это о](https://meduza.io/feature/2026/12/20/pochemu-vozmozhnoe-vozvraschenie-pamyatnika-dzerzhinskomu-na-lubyanku-eto-ochen-trevozhnyy-signal-dlya-rossiyskogo-obschestva) |
| 16 | 200 | 914 | 2026-12-19 | Sat, 19 Dec 2026 21:03:16 | Meduza | [США считают, что за взрывами на заводе в Сербии стоит военная разведка](https://meduza.io/news/2026/12/19/ssha-schitayut-chto-za-vzryvami-na-zavode-v-serbii-stoit-voennaya-razvedka-rossii) |
| 17 | 200 | 1704 | 2026-12-19 | Sat, 19 Dec 2026 20:57:08 | Meduza | [В Китае отменили показы «Дюны» из-за Далай-ламы. Художник по костюмам ](https://meduza.io/news/2026/12/19/v-kitae-otmenili-pokazy-dyuny-iz-za-dalay-lamy-hudozhnik-po-kostyumam-rasskazala-chto-vdohnovlyalas-ego-naryadom-dlya-obraza-geroya-timoti-shalame) |
| 18 | 200 | 2393 | 2026-12-19 | Sat, 19 Dec 2026 20:57:00 | Meduza | [Раскрыты имена двух летчиков, которые бомбят Украину](https://meduza.io/feature/2026/12/19/zhurnalisty-vyyasnili-imena-dvuh-rossiyskih-letchikov-oni-bombyat-ukrainu-i-publikuyut-v-telegrame-video-atak) |
| 19 | 200 | 3087 | 2026-12-19 | Sat, 19 Dec 2026 19:48:46 | Meduza | [В Россию сбежал Эндрю Ман, осужденный в США за взлом Motorola. Он угна](https://meduza.io/feature/2026/12/19/v-rossiyu-sbezhal-endryu-man-osuzhdennyy-v-ssha-za-vzlom-motorola-on-ugnal-samolet-i-uletel-v-kanadu-otkuda-dobralsya-do-moskvy) |
| 20 | 200 | 5623 | 2026-12-19 | Sat, 19 Dec 2026 19:07:55 | Meduza | [Россия ждет войны с Западом. Как это оценивают разведки Европы](https://meduza.io/feature/2026/12/19/voyna) |

## Дождь (`tvrain`)

- **Вердикт:** RSS, всё хорошо — лента https://tvrain.tv/export/rss/all.xml, самый свежий материал 2026-12-20
- ⚠ автор у всех материалов один и тот же («TV Rain; Inc») — это название издания, а не автор
- **Главная:** 200, ссылок на материалы 41 (свежих за 2 дн.: 0); **robots.txt:** 200, карты сайта: ['https://tvrain.tv/sitemap/xml/sitemap.xml']
- **Способ сбора:** rss https://tvrain.tv/export/rss/all.xml; даты 2026-12-18 … 2026-12-20; авторов: 1
- **Что пробовали:**
  - rss `https://tvrain.tv/export/rss/all.xml` → 200, items: 60, newest: 2026-12-20, homepage_overlap_pct: 53.7
  - rss `https://tvrain.tv/export/rss/news.xml` → 200, items: 60, newest: 2026-12-20, homepage_overlap_pct: 39.0
  - rss `https://tvrain.ru/export/rss/all.xml` → 200, items: 60, newest: 2026-12-20, homepage_overlap_pct: 53.7
  - rss `https://rss.simplecast.com/podcasts/7121/rss` → 404, items: 0
- **Кандидаты в правила исключения** (встречено / из них с коротким текстом):
  - `path:/teleshow/`: 4 / 0
  - `title:\bвидео\b`: 2 / 0

| # | Статус | Текст | Дата (стр.) | Дата (лента) | Автор | Заголовок |
|---|---|---|---|---|---|---|
| 1 | 200 | 307 | 2026-12-20 | Sun, 20 Dec 2026 23:07:51 | TV Rain; Inc | [Ургант об Охлобыстине. Как отменили Собчак. Навка о Пескове. Путин гим](https://tvrain.tv/teleshow/drama-queens/urgant-ob-ohlobystine-kak-otmenili-sobchak-navka-o-peskove-putin-gimnopisets-lebedev-protiv-zhenschin-579708) |
| 2 | 200 | 469 | 2026-12-20 | Sun, 20 Dec 2026 22:52:41 | TV Rain; Inc | [Полный блэкаут в Крыму. Жители Благовещенска замерзают. Зеленский прот](https://tvrain.tv/teleshow/here_and_now/news-201226-18-579707) |
| 3 | 200 | 1135 | 2026-12-20 | Sun, 20 Dec 2026 18:56:58 | TV Rain; Inc | [Некоторые европейские разведки стали скрывать от США данные о планах у](https://tvrain.tv/news/nekotorye-evropejskie-razvedki-stali-skryvat-ot-ssha-dannye-o-planah-ukrainskih-udarov-utverzhdaet-wsj-579706) |
| 4 | 200 | 396 | 2026-12-20 | Sun, 20 Dec 2026 18:33:03 | TV Rain; Inc | [Новый удар по Крымскому мосту. Россия может стоять за взрывом в Сербии](https://tvrain.tv/teleshow/here_and_now/news-201226-14-579697) |
| 5 | 200 | 1491 | 2026-12-20 | Sun, 20 Dec 2026 18:27:24 | TV Rain; Inc | [Браки с 14 лет разрешили в оккупированной части Запорожской области](https://tvrain.tv/news/detskaja-ombudsmen-okkupirovannoj-chasti-zaporozhskoj-oblasti-ne-smogla-objasnit-zachem-tam-razreshili-braki-s-14-let-579705) |
| 6 | 200 | 720 | 2026-12-20 | Sun, 20 Dec 2026 17:51:59 | TV Rain; Inc | [В некоторых «Вкусвиллах» в Москве дорогую рыбу убрали с прилавков из-з](https://tvrain.tv/news/v-nekotoryh-vkusvillah-v-moskve-doroguju-rybu-ubrali-s-prilavkov-iz-za-krazh-i-vydajut-po-prosbe-pokupatelej-579704) |
| 7 | 200 | 1489 | 2026-12-20 | Sun, 20 Dec 2026 16:56:33 | TV Rain; Inc | [НАСА обнаружило НЛО в Солнечной системе? Что это на самом деле](https://tvrain.tv/news/odno-iz-samyh-obsuzhdaemyh-video-poslednih-dnej-nlo-obnaruzhennoe-nasa-v-solnechnoj-sisteme-tak-vot-eto-ne-inoplanetjane-579703) |
| 8 | 200 | 734 | 2026-12-20 | Sun, 20 Dec 2026 16:44:49 | TV Rain; Inc | [В ВСУ заявили, что поразили железнодорожную часть Крымского моста](https://tvrain.tv/news/v-vsu-zajavili-chto-porazili-zheleznodorozhnuju-chast-krymskogo-mosta-579702) |
| 9 | 200 | 917 | 2026-12-20 | Sun, 20 Dec 2026 16:02:03 | TV Rain; Inc | [Гендиректора организации по проведению праздников задержали после пожа](https://tvrain.tv/news/gendirektora-organizatsii-po-provedeniju-prazdnikov-zaderzhali-posle-pozhara-v-restorane-butler-v-tsentre-moskvy-579701) |
| 10 | 200 | 474 | 2026-12-20 | Sun, 20 Dec 2026 14:33:03 | TV Rain; Inc | [Песков не знал, что Путин написал строчки для гимна России](https://tvrain.tv/news/peskov-ne-znal-chto-putin-napisal-strochki-dlja-gimna-rossii-579700) |
| 11 | 200 | 543 | 2026-12-20 | Sun, 20 Dec 2026 14:29:37 | TV Rain; Inc | [В Иране вслед за Ираком запретили продавать GTA VI](https://tvrain.tv/news/v-irane-vsled-za-irakom-zapretili-prodavat-gta-vi-579699) |
| 12 | 200 | 8656 | 2026-12-20 | Sun, 20 Dec 2026 13:46:05 | TV Rain; Inc | [Чем опасен ИИ для человека?](https://tvrain.tv/news/nas-ubet-ne-jadernyj-udar-nanesennyj-ai-a-udushajuschaja-bjurokratija-kotoruju-on-vydumaet-ekspert-o-tom-stoit-li-bojatsja-stremitelnogo-razvitija-ii-i-kakih-peremen-zhdat-v-blizhajshee-vremja-579644) |
| 13 | 200 | 1318 | 2026-12-20 | Sun, 20 Dec 2026 13:43:00 | TV Rain; Inc | [Еврокомиссия предложила не выдавать многократные шенгенские визы росси](https://tvrain.tv/news/evrokomissija-predlozhila-ne-vydavat-mnogokratnye-shengenskie-vizy-rossijanam-kotorye-zhivut-za-granitsej-579698) |
| 14 | 200 | 752 | 2026-12-20 | Sun, 20 Dec 2026 13:04:34 | TV Rain; Inc | [В Белгородской и Брянской областях из-за украинских ударов погибли чет](https://tvrain.tv/news/v-belgorodskoj-i-brjanskoj-oblastjah-iz-za-ukrainskih-udarov-pogibli-chetyre-cheloveka-14-raneny-579696) |
| 15 | 200 | 734 | 2026-12-20 | Sun, 20 Dec 2026 12:58:06 | TV Rain; Inc | [За сутки в Запорожье из-за российских ударов погибли четыре человека, ](https://tvrain.tv/news/za-sutki-v-zaporozhe-iz-za-rossijskih-udarov-pogibli-chetyre-cheloveka-65-raneny-579695) |
| 16 | 200 | 1896 | 2026-12-20 | Sun, 20 Dec 2026 12:12:56 | TV Rain; Inc | [FT: Зеленский не может найти посла в США. Главные кандидаты отказывают](https://tvrain.tv/news/ft-zelenskij-ne-mozhet-najti-posla-v-ssha-glavnye-kandidaty-otkazyvajutsja-ili-dajut-ponjat-chto-im-eto-neinteresno-579694) |
| 17 | 200 | 1304 | 2026-12-20 | Sun, 20 Dec 2026 10:58:47 | TV Rain; Inc | [Россиянина оштрафовали за лайк чужому комментарию под видео, где беспи](https://tvrain.tv/news/rossijanina-oshtrafovali-za-lajk-chuzhomu-kommentariju-pod-video-gde-bespilotniki-vsu-ubivajut-rossijskih-soldat-579693) |
| 18 | 200 | 1358 | 2026-12-20 | Sun, 20 Dec 2026 10:34:15 | TV Rain; Inc | [Американская разведка обвинила Кремль во взрывах на заводе в Сербии, г](https://tvrain.tv/news/amerikanskaja-razvedka-obvinila-kreml-vo-vzryvah-na-zavode-v-serbii-gde-pogibli-ne-menshe-16-chelovek-579692) |
| 19 | 200 | 646 | 2026-12-20 | Sun, 20 Dec 2026 10:23:05 | TV Rain; Inc | [Украинские военные снова атаковали Крымский мост](https://tvrain.tv/news/ukrainskie-voennye-snova-atakovali-krymskij-most-579691) |
| 20 | 200 | 481 | 2026-12-19 | Sat, 19 Dec 2026 19:10:44 | TV Rain; Inc | [Мощная атака дронов на юг России. Герасимов: НАТО готовит блокаду Кали](https://tvrain.tv/teleshow/here_and_now/moschnaja-ataka-dronov-579682) |

## Euronews (ru) (`euronews`)

- **Вердикт:** RSS, всё хорошо — лента https://ru.euronews.com/rss, самый свежий материал 2026-12-20
- **Главная:** 200, ссылок на материалы 70 (свежих за 2 дн.: 39); **robots.txt:** 200, карты сайта: ['https://ru.euronews.com/news.xml', 'https://ru.euronews.com/sitemap/articles.xml', 'https://ru.euronews.com/sitemap/ai-translated.xml', 'https://ru.euronews.com/sitemap/external-pages.xml', 'https://ru.euronews.com/sitemap/internal-pages.xml', 'https://ru.euronews.com/sitemap/lettered-pages/tags.xml', 'https://ru.euronews.com/sitemap/lettered-pages/programs.xml', 'https://ru.euronews.com/sitemap/lettered-pages/themes.xml', 'https://ru.euronews.com/sitemap/lettered-pages/contributors.xml', 'https://ru.euronews.com/sitemap/lettered-pages/countries.xml', 'https://ru.euronews.com/sitemap/lettered-pages/hubs.xml', 'https://ru.euronews.com/sitemap/lettered-pages/verticals.xml', 'https://ru.euronews.com/sitemap/lettered-pages/continents.xml']
- **Способ сбора:** rss https://ru.euronews.com/rss; даты 2026-12-18 … 2026-12-20; авторов: 10
- **Что пробовали:**
  - rss `https://ru.euronews.com/rss` → 200, items: 50, newest: 2026-12-20, homepage_overlap_pct: 52.9
- **Кандидаты в правила исключения** (встречено / из них с коротким текстом):
  - `path:/video/`: 2 / 0
  - `title:\bвидео\b`: 2 / 0
  - `title:выпуск`: 2 / 0
  - `title:новости дня`: 2 / 0

| # | Статус | Текст | Дата (стр.) | Дата (лента) | Автор | Заголовок |
|---|---|---|---|---|---|---|
| 1 | 200 | 4576 | 2026-12-20 | Sun, 20 Dec 2026 21:03:06 | Saskia O'Donoghue | [В Ливане разгорелись протесты из-за разоружения «Хезболлах»](https://ru.euronews.com/2026/12/20/lebanon-protests-hezbollah) |
| 2 | 200 | 6023 | 2026-12-20 | Sun, 20 Dec 2026 20:50:52 |  | [Ирак: удар дрона по танкеру у Басры временно остановил перекачку нефти](https://ru.euronews.com/2026/12/20/iraq-basra-drones-oil-tankers) |
| 3 | 200 | 2165 | 2026-12-20 | Sun, 20 Dec 2026 19:58:30 | Илья Суламанидзе | [Мастерс по дзюдо в Душанбе стал зрелищным завершением сезона 2026 года](https://ru.euronews.com/2026/12/20/ru-dushanbe-world-judo-masters-delivers-a-spectacular-finale-to-2026) |
| 4 | 200 | 939 | 2026-12-20 | Sun, 20 Dec 2026 19:25:29 | Nina Borowski | [Вводится новый налог на рейсы в аэропорт Париж – Шарль-де-Голль](https://ru.euronews.com/2026/12/20/paris-cdg-new-tax) |
| 5 | 200 | 653 | 2026-12-20 | Sun, 20 Dec 2026 18:00:16 |  | [Видео. Новости дня / 20 декабря 2026 г. — вечерний выпуск](https://ru.euronews.com/video/2026/12/20/novosti-dnya-20-dekabrya-2026-g-vechernij-vypusk) |
| 6 | 200 | 6417 | 2026-12-20 | Sun, 20 Dec 2026 17:35:09 |  | [Япония утвердила оборонный план на 410 млрд долларов. Соседи недовольн](https://ru.euronews.com/2026/12/20/japan-defence-expences) |
| 7 | 200 | 3671 | 2026-12-20 | Sun, 20 Dec 2026 17:01:35 | Saskia O'Donoghue | [Франция ликвидирует последствия протестов, торговцы говорят о падении ](https://ru.euronews.com/2026/12/20/france-protests-police-action-shops) |
| 8 | 200 | 1998 | 2026-12-20 | Sun, 20 Dec 2026 16:45:32 | Cecilia Attanasio Ghezzi | [Сикстинская капелла: белая пленка закрывает фрески напротив «Страшного](https://ru.euronews.com/2026/12/20/a-white-patina-obscures-the-frescoes-on-the-wall-opposite-the-last-judgment-in-the-sistine) |
| 9 | 200 | 1300 | 2026-12-20 | Sun, 20 Dec 2026 16:14:20 | Konstantinos Tsellos | [«Амальтея»: в Газу направили 700 тонн гуманитарной помощи](https://ru.euronews.com/2026/12/20/cyprus-gaza-humanitarian-aid) |
| 10 | 200 | 2863 | 2026-12-20 | Sun, 20 Dec 2026 15:22:00 | Nathan Rennolds | [Глава ВОЗ посетил восток ДР Конго и призвал к гуманитарным перемириям ](https://ru.euronews.com/2026/12/20/who-chief-visits-ebola-stricken-eastern-congo-as-he-calls-for-humanitarian-truces) |
| 11 | 200 | 7220 | 2026-12-20 | Sun, 20 Dec 2026 15:04:45 | Nela Heidner | [Музеи и власти ФРГ спорят из-за поднятой со дня исторической подлодки](https://ru.euronews.com/2026/12/20/germany-submarine-argument) |
| 12 | 200 | 2092 | 2026-12-20 | Sun, 20 Dec 2026 14:49:41 | Nathan Rennolds | [Иордания казнила девятерых осуждённых за терроризм — крупнейшая казнь ](https://ru.euronews.com/2026/12/20/jordan-execution-terrorism) |
| 13 | 200 | 3363 | 2026-12-20 | Sun, 20 Dec 2026 12:51:57 | Mohamed Elashi | [Египет строит торговый коридор через Синай, связывающий Европу с Иорда](https://ru.euronews.com/2026/12/20/egypt-constructs-a-new-trade-route-across-sinai-to-connect-europe-with-jordan-iraq-and-syr) |
| 14 | 200 | 3407 | 2026-12-20 | Sun, 20 Dec 2026 12:27:41 | Adnan Leal | [Европарламент в докладе допустил исчезновение нынешнего ЕС к 2040 году](https://ru.euronews.com/2026/12/20/eu-future-report-destruction-risks-new-members) |
| 15 | 200 | 1399 | 2026-12-20 | Sun, 20 Dec 2026 12:00:39 | Jesús Maturana | [Лотерея де Навидад‑2026: ИИ‑симулятор выдал номер 43 721](https://ru.euronews.com/2026/12/20/simulation-of-the-2026-christmas-lottery-draw-which-number-will-come-out-according-to-ai) |
| 16 | 200 | 653 | 2026-12-20 | Sun, 20 Dec 2026 12:00:33 |  | [Видео. Новости дня / 20 декабря 2026 г. — дневной выпуск](https://ru.euronews.com/video/2026/12/20/novosti-dnya-20-dekabrya-2026-g-dnevnoj-vypusk) |
| 17 | 200 | 1853 | 2026-12-20 | Sun, 20 Dec 2026 11:58:04 | Nathan Rennolds | [Москва: Украина нанесла новый удар по Крымскому мосту](https://ru.euronews.com/2026/12/20/ukraine-russia-crimea-bridge) |
| 18 | 200 | 4112 | 2026-12-20 | Sun, 20 Dec 2026 11:35:00 | Nela Heidner | [Мечи Ульфберта: как престижное оружие викингов стало загадкой для учён](https://ru.euronews.com/2026/12/20/mysterious-ulfberht-swords-who-forged-the-legendary-weapons-of-the-vikings) |
| 19 | 200 | 1868 | 2026-12-20 | Sun, 20 Dec 2026 09:33:11 | Nathan Rennolds | [Протесты против нового правительства Израиля в Тель-Авиве переросли в ](https://ru.euronews.com/2026/12/20/israel-protests-police-government) |
| 20 | 200 | 2089 | 2026-12-20 | Sun, 20 Dec 2026 09:29:44 | Nathan Rennolds | [Разведка США считает, что за смертельным взрывом на сербском заводе ст](https://ru.euronews.com/2026/12/20/usa-serbia-russia-explosion) |

## SVTV (`svtv`)

- **Вердикт:** издание не обновляется — самый свежий материал и в источнике, и на главной — 2026-11-10 (41 дн. назад); сбор технически работает (rss: https://svtv.org/feed/rss/)
- ⚠ в ленте только 0.0% материалов с главной — лента может быть неполной
- **Главная:** 200, ссылок на материалы 42 (свежих за 2 дн.: 0); **robots.txt:** 200, карты сайта: ['https://svtv.org/sitemap.xml']
- **Способ сбора:** rss https://svtv.org/feed/rss/; даты 2026-11-06 … 2026-11-10; авторов: 2
- **Что пробовали:**
  - rss `https://svtv.org/feed/rss/` → 200, items: 30, newest: 2026-11-10, homepage_overlap_pct: 0.0
  - rss `https://svtv.org/news/rss/` → 404, items: 0
- **Рубрики в ленте:** Новость (20)

| # | Статус | Текст | Дата (стр.) | Дата (лента) | Автор | Заголовок |
|---|---|---|---|---|---|---|
| 1 | 200 | 2973 | 2026-11-10 | Вт, 10 Ноя 2026 19:55:07  | Hadon Hristov | [США первыми в мире отказались от проверки «прав человека» от ООН](https://svtv.org/news/2026-11-10/ssha-pervymi-v-mire-otkazalis-ot-proverki) |
| 2 | 200 | 3273 | 2026-11-10 | Вт, 10 Ноя 2026 18:09:30  | Hadon Hristov | [Осуждённый в 1959 году житель Башкортостана получил компенсацию за пот](https://svtv.org/news/2026-11-10/osuzhdionnyi-v-1959-godu-zhitel-bashkortostana) |
| 3 | 200 | 3507 | 2026-11-10 | Вт, 10 Ноя 2026 16:07:14  | Hadon Hristov | [Правозащитника Алексея Соколова обвинили в «госизмене» за «дискредитац](https://svtv.org/news/2026-11-10/pravozashchitnika-alekseia-sokolova-obvinili) |
| 4 | 200 | 2717 | 2026-11-10 | Вт, 10 Ноя 2026 13:59:23  | Hadon Hristov | [Из-за вакцины «Мультикан-8» погибло как минимум 128 собак](https://svtv.org/news/2026-11-10/iz-za-vaktsiny-multikan-8-pogiblo-kak) |
| 5 | 200 | 2560 | 2026-11-10 | Вт, 10 Ноя 2026 12:39:06  | Hadon Hristov | [Литва решила задерживать российское зерно в портах под предлогом прове](https://svtv.org/news/2026-11-10/litva-reshila-zaderzhivat-rossiiskoe-zerno) |
| 6 | 200 | 2746 | 2026-11-10 | Вт, 10 Ноя 2026 10:37:40  | Hadon Hristov | [В Венгрии против банка OTP завели дело о дискриминации российских беже](https://svtv.org/news/2026-11-10/v-vengrii-protiv-banka-otp-zaveli-delo-o) |
| 7 | 200 | 3098 | 2026-11-09 | Пн, 09 Ноя 2026 20:21:44  | Hadon Hristov | [Крупнейший банк Мальдив отказался сотрудничать с россиянами после расс](https://svtv.org/news/2026-11-09/krupneishii-bank-maldiv-otkazalsia-sotrudnichat) |
| 8 | 200 | 2424 | 2026-11-09 | Пн, 09 Ноя 2026 18:07:35  | Hadon Hristov | [Россияне в рекордных количествах выезжали в Грузию, Армению и Сербию в](https://svtv.org/news/2026-11-09/rossiiane-v-rekordnykh-kolichestvakh-vyezzhali) |
| 9 | 200 | 2894 | 2026-11-09 | Пн, 09 Ноя 2026 16:50:25  | Hadon Hristov | [ФСБ помогла организовать поток нелегальных мигрантов в Европу через Бе](https://svtv.org/news/2026-11-09/fsb-pomogla-organizovat-potok-nelegalnykh) |
| 10 | 200 | 4069 | 2026-11-09 | Пн, 09 Ноя 2026 14:48:14  | Hadon Hristov | [Сенат запустил расследование о конфликте интересов Tether и администра](https://svtv.org/news/2026-11-09/senat-zapustil-rassledovanie-o-konflikte) |
| 11 | 200 | 3948 | 2026-11-09 | Пн, 09 Ноя 2026 12:18:32  | Hadon Hristov | [«Роснефть» ограничила выдачу бензина на заправках. Крупная московская ](https://svtv.org/news/2026-11-09/rosneft-ogranichila-vydachu-benzina) |
| 12 | 200 | 2702 | 2026-11-09 | Пн, 09 Ноя 2026 10:35:53  | Hadon Hristov | [Турецкие чиновники создают нейросеть-доносчицу для цензуры в интернете](https://svtv.org/news/2026-11-09/turetskie-chinovniki-sozdaiut-neiroset) |
| 13 | 200 | 3161 | 2026-11-08 | Вс, 08 Ноя 2026 20:26:05  | Hadon Hristov | [Суд в Айове обязал заксобрание пустить «сатанистов» провести свои меро](https://svtv.org/news/2026-11-08/sud-v-aiove-obiazal-zaksobranie-pustit) |
| 14 | 200 | 3777 | 2026-11-08 | Вс, 08 Ноя 2026 19:00:12  | Hadon Hristov | [Суд в США заблокировал строительство Триумфальной арки Трампа в Вашинг](https://svtv.org/news/2026-11-08/sud-v-ssha-zablokiroval-stroitelstvo-triumfalnoi) |
| 15 | 200 | 3024 | 2026-11-08 | Вс, 08 Ноя 2026 17:01:57  | Hadon Hristov | [Генпрокуратура Польши завела дело о теракте после стрельбы в Кракове](https://svtv.org/news/2026-11-08/genprokuratura-polshi-zavela-delo-o-terakte) |
| 16 | 200 | 2898 | 2026-11-08 | Вс, 08 Ноя 2026 15:39:47  | Hadon Hristov | [Жителя Карелии с медалью за «содействие СВО» приговорили к 5 годам кол](https://svtv.org/news/2026-11-08/zhitelia-karelii-s-medaliu-za-sodeistvie-svo-prigovorili) |
| 17 | 200 | 2682 | 2026-11-08 | Вс, 08 Ноя 2026 13:50:00  | Hadon Hristov | [В аэропорту Берлина неизвестные начали опрашивать россиян насчёт мобил](https://svtv.org/news/2026-11-08/v-aeroportu-berlina-neizvestnye-nachali) |
| 18 | 200 | 3304 | 2026-11-08 | Вс, 08 Ноя 2026 12:31:27  | Hadon Hristov | [Мишустин выделил почти 900 миллионов рублей на бронированные машины «с](https://svtv.org/news/2026-11-08/mishustin-vydelil-pochti-900-millionov-rublei) |
| 19 | 200 | 2755 | 2026-11-08 | Вс, 08 Ноя 2026 10:36:14  | Hadon Hristov | [«Гражданина СССР» приговорили к принудительному лечению за свастику на](https://svtv.org/news/2026-11-08/grazhdanina-sssr-prigovorili-k) |
| 20 | 200 | 1466 | 2026-11-07 | Сб, 07 Ноя 2026 19:46:23  | Kirill Brodski | [Финляндия планирует построить противотанковые заграждения на границе с](https://svtv.org/news/2026-11-07/finliandiia-planiruet-postroit-protivotankovye) |

## Фонтанка (`fontanka`)

- **Вердикт:** RSS, всё хорошо — лента https://www.fontanka.ru/rss-feeds/rss.xml, самый свежий материал 2026-12-20
- **Главная:** 200, ссылок на материалы 100 (свежих за 2 дн.: 72); **robots.txt:** 200, карты сайта: ['https://www.fontanka.ru/sitemaps/index.xml.gz']
- **Способ сбора:** rss https://www.fontanka.ru/rss-feeds/rss.xml; даты 2026-12-19 … 2026-12-20; авторов: 8
- **Что пробовали:**
  - rss `https://www.fontanka.ru/rss-feeds/rss.xml` → 200, items: 100, newest: 2026-12-20, homepage_overlap_pct: 69.0
  - rss `https://fontanka.ru/rss-feeds/rss.xml` → 200, items: 100, newest: 2026-12-20, homepage_overlap_pct: 69.0
- **Кандидаты в правила исключения** (встречено / из них с коротким текстом):
  - `title:какой сегодня праздник`: 1 / 0
- **Рубрики в ленте:** Образ жизни (6), Общество (6), Происшествия (3), Власть (3), Спорт (1), Авто (1), Еда (1), Бизнес (1)

| # | Статус | Текст | Дата (стр.) | Дата (лента) | Автор | Заголовок |
|---|---|---|---|---|---|---|
| 1 | 200 | 3211 | 2026-12-21 | Sun, 20 Dec 2026 22:30:28 | Денис Лебедев | [Какой сегодня праздник, 21 декабря 2026 года: зимнее солнцестояние, Де](https://fontanka.ru/2026/12/21/76846541) |
| 2 | 200 | 2732 | 2026-12-21 | Sun, 20 Dec 2026 22:11:51 | Милена Солдатенко | [Потрогать, понюхать и не спешить домой. Как выбрать новогоднюю елку, ч](https://fontanka.ru/2026/12/21/76846511) |
| 3 | 200 | 886 | 2026-12-21 | Sun, 20 Dec 2026 21:56:45 | Артур Токарев | [Капитан полиции несколько часов сидел рядом с лосем, застрявшим в кана](https://fontanka.ru/2026/12/21/76846523) |
| 4 | 200 | 1038 | 2026-12-21 | Sun, 20 Dec 2026 21:45:23 | Милена Солдатенко | [На ногах остался только судья. Два боксера в Англии одновременно отпра](https://fontanka.ru/2026/12/21/76846522) |
| 5 | 200 | 1501 | 2026-12-21 | Sun, 20 Dec 2026 21:37:12 | Милена Солдатенко | [Земля потянется к теплу. Когда можно будет увидеть самое большое Солнц](https://fontanka.ru/2026/12/21/76846520) |
| 6 | 200 | 1663 | 2026-12-21 | Sun, 20 Dec 2026 21:22:47 | Милена Солдатенко | [«В лучшем случае еще четыре года лечения». Маргарита Симоньян рассказа](https://fontanka.ru/2026/12/21/76846528) |
| 7 | 200 | 2467 | 2026-12-21 | Sun, 20 Dec 2026 21:08:32 | Милена Солдатенко | [Разговоры с котами, возвращение гуманитариев и Трамп в Пхеньяне. Bloom](https://fontanka.ru/2026/12/21/76846517) |
| 8 | 200 | 7700 | 2026-12-21 | Sun, 20 Dec 2026 21:00:00 | Мария Джанлы | [Пора выгнать тьму вон! 10 уютных традиций зимнего солнцестояния 21 дек](https://fontanka.ru/2026/12/21/76845998) |
| 9 | 200 | 863 | 2026-12-20 | Sun, 20 Dec 2026 20:54:18 | Виктория Трофимова | [В турецком Эрзуруме пассажиры не смогли выйти из самолета из-за того, ](https://fontanka.ru/2026/12/20/76846506) |
| 10 | 200 | 1512 | 2026-12-20 | Sun, 20 Dec 2026 20:40:32 | Артур Токарев | [Служил в вермахте, имел в подчинении Марусю. Немецкий Bild нашел среди](https://fontanka.ru/2026/12/20/76846515) |
| 11 | 200 | 5750 | 2026-12-20 | Sun, 20 Dec 2026 20:38:00 | Кристина Калинина | [«Главное — не дергать ручку». Как решить типичные зимние проблемы с ма](https://fontanka.ru/2026/12/20/76845962) |
| 12 | 200 | 1757 | 2026-12-20 | Sun, 20 Dec 2026 20:25:11 | Милена Солдатенко | [Папа римский обратился к России и Украине](https://fontanka.ru/2026/12/20/76846514) |
| 13 | 200 | 1822 | 2026-12-20 | Sun, 20 Dec 2026 20:11:29 | Милена Солдатенко | [Марин Ле Пен пообещала не оставлять Украину без оружия в случае победы](https://fontanka.ru/2026/12/20/76846513) |
| 14 | 200 | 2434 | 2026-12-20 | Sun, 20 Dec 2026 19:57:09 | Милена Солдатенко | [Тысячи жителей Тбилиси вышли на улицы в защиту бездомных животных](https://fontanka.ru/2026/12/20/76846510) |
| 15 | 200 | 2061 | 2026-12-20 | Sun, 20 Dec 2026 19:29:51 | Милена Солдатенко | [Экс-президента Армении Кочаряна доставили из СИЗО в больницу](https://fontanka.ru/2026/12/20/76846500) |
| 16 | 200 | 7540 | 2026-12-20 | Sun, 20 Dec 2026 19:28:00 | Стас Соколов | [Оливье: двухвековая история самого новогоднего салата и 5 старинных ре](https://fontanka.ru/2026/12/20/76845143) |
| 17 | 200 | 1881 | 2026-12-20 | Sun, 20 Dec 2026 19:13:26 | Милена Солдатенко | [Дизель не разгонится. Эксперты оценили перспективы экспорта российског](https://fontanka.ru/2026/12/20/76846501) |
| 18 | 200 | 1047 | 2026-12-20 | Sun, 20 Dec 2026 18:58:53 | Виктория Трофимова | [В Ленобласти нашли двух щенков застреленной собаки. Они пришли в родну](https://fontanka.ru/2026/12/20/76846484) |
| 19 | 200 | 1830 | 2026-12-20 | Sun, 20 Dec 2026 18:44:05 | Виктория Трофимова | [За день в РФ сбили 49 БПЛА: массированная атака под Белгородом, есть п](https://fontanka.ru/2026/12/20/76846498) |
| 20 | 200 | 3009 | 2026-12-20 | Sun, 20 Dec 2026 18:29:00 | Анна Хемлих | [Эти три прически легко повторить и сочетать: лучшие варианты для Новог](https://fontanka.ru/2026/12/20/76845133) |

## DOXA (`doxa`)

- **Вердикт:** нужны селекторы — источник list: https://doxa.team/news; текст извлекается, но вместе со служебной плашкой в начале — нужен селектор или правило вырезания
- ⚠ автор у всех материалов один и тот же («DOXA team») — это название издания, а не автор
- ⚠ у 13 из 14 материалов текст начинается одинаково: «Если вы находитесь в России или планируете в нее возвращатьс…» — это служебная плашка, её нужно вырезать до построения лида
- **Главная:** 200, ссылок на материалы 73 (свежих за 2 дн.: 0); **robots.txt:** 200, карты сайта: ['https://doxa.team/sitemap.xml']
- **Способ сбора:** list https://doxa.team/news; даты 2025-09-30 … 2026-12-18; авторов: 1
- **Что пробовали:**
  - rss `https://doxa.team/rss` → 404, items: 0
  - rss `https://doxa.team/feed` → 404, items: 0
  - rss `https://doxa.team/rss.xml` → 404, items: 0
  - sitemap `https://doxa.team/sitemap.xml` → 200, items: 11, article_items: 0
  - list `https://doxa.team/news` → 200, items: 14

| # | Статус | Текст | Дата (стр.) | Дата (лента) | Автор | Заголовок |
|---|---|---|---|---|---|---|
| 1 | 200 | 6987 | 2026-12-18 | 2026-12-18 | DOXA team | [CNN: США готовят военную операцию на Кубе](https://doxa.team/news/2026-12-18-cnn-us-military-operation-cuba-planning) |
| 2 | 200 | 2976 | 2026-12-18 | 2026-12-18 | DOXA team | [40 вузов РФ принуждали студентов ставить «Макс»](https://doxa.team/news/2026-12-18-doxa-40-vuzov-max-messenger-2026) |
| 3 | 200 | 4316 | 2026-12-18 | 2026-12-18 | DOXA team | [Удар Израиля по посту ООН в Сирии: погибли миротворцы](https://doxa.team/news/2026-12-18-israel-un-syria-strike) |
| 4 | 200 | 3406 | 2026-12-17 | 2026-12-17 | DOXA team | [Anna's Archive закрывается после утраты серверов](https://doxa.team/news/2026-12-17-annas-archive-closing) |
| 5 | 200 | 3115 | 2026-12-17 | 2026-12-17 | DOXA team | [ГИТР подтвердил домогательства Павла Платонова](https://doxa.team/news/2026-12-17-gitr-platonov-domogatelstva-studentki) |
| 6 | 200 | 8508 | 2026-12-17 | 2026-12-17 | DOXA team | [Суд запретил книгу «Инфернальный феминизм»](https://doxa.team/news/2026-12-17-infernalnyi-feminizm-zapret) |
| 7 | 200 | 10963 | 2026-12-16 | 2026-12-16 | DOXA team | [ИИ-вербовка африканцев на войну в России](https://doxa.team/news/2026-12-16-russia-africa-ai-recruitment-war) |
| 8 | 200 | 5839 | 2026-12-16 | 2026-12-16 | DOXA team | [Погром ультраправых в Иерусалиме](https://doxa.team/news/2026-12-16-israel-right-wing-pogrom-jerusalem-new-government) |
| 9 | 200 | 8028 | 2026-12-16 | 2026-12-16 | DOXA team | [Обмен 3404 пленными между Россией и Украиной](https://doxa.team/news/2026-12-16-russia-ukraine-prisoner-exchange-belarus) |
| 10 | 200 | 5983 | 2026-12-15 | 2026-12-15 | DOXA team | [Украинки пожаловались в ООН на насилие военных РФ](https://doxa.team/news/2026-12-15-ukrainki-zhaloba-oon-nasilie-rf) |
| 11 | 200 | 4775 | 2026-12-15 | 2026-12-15 | DOXA team | [Штурм сквота Rigaer94 в Берлине: баррикады и задержания](https://doxa.team/news/2026-12-15-berlin-rigaer94-shturm) |
| 12 | 200 | 8521 | 2026-12-15 | 2026-12-15 | DOXA team | [G20 в Майами: Путин, Трамп и переговоры по Украине](https://doxa.team/news/2026-12-15-miami-putin-trump-ukraine) |
| 13 | 200 | 105828 | 2026-10-02 | 2026-10-02 | DOXA team | [Хроника войны в Украине и в России](https://doxa.team/news/2026-10-02-war) |
| 14 | 200 | 14389 | 2025-09-30 | 2025-09-30 | DOXA team | [ООН снова заседает, чтобы достичь климатических соглашений. Может ли э](https://doxa.team/news/2025-09-30-un-climate) |

## Ведомости (`vedomosti`)

- **Вердикт:** RSS, всё хорошо — лента https://www.vedomosti.ru/rss/news.xml, самый свежий материал 2026-12-21
- ⚠ в ленте только 2.0% материалов с главной — лента может быть неполной
- **Главная:** 200, ссылок на материалы 99 (свежих за 2 дн.: 41); **robots.txt:** 200, карты сайта: ['https://www.vedomosti.ru/sitemap.xml', 'https://www.vedomosti.ru/sitemap.xml', 'https://www.vedomosti.ru/sitemap.xml', 'https://www.vedomosti.ru/sitemap.xml']
- **Способ сбора:** rss https://www.vedomosti.ru/rss/news.xml; даты 2026-12-18 … 2026-12-21; авторов: 4
- **Что пробовали:**
  - rss `https://www.vedomosti.ru/rss/news.xml` → 200, items: 200, newest: 2026-12-21, homepage_overlap_pct: 2.0
  - rss `https://www.vedomosti.ru/rss/news` → 200, items: 200, newest: 2026-12-21, homepage_overlap_pct: 2.0
  - rss `https://www.vedomosti.ru/rss/articles` → 200, items: 200, newest: 2026-12-21, homepage_overlap_pct: 67.7
  - rss `https://vedomosti.ru/rss/articles` → 200, items: 200, newest: 2026-12-21, homepage_overlap_pct: 67.7
  - rss `https://vedomosti.ru/rss/news` → 200, items: 200, newest: 2026-12-21, homepage_overlap_pct: 2.0
  - rss `https://vedomosti.ru/rss/issue` → 200, items: 28, newest: 2026-12-21, homepage_overlap_pct: 28.3
- **Рубрики в ленте:** Политика / Международные новости (9), Общество (3), Политика / Международные отношения (2), Технологии / Интернет и digital (1), Политика / Армия и спецслужбы (1), Бизнес / Транспорт (1), Инвестиции / Регулирование (1), Экономика / Налоги и сборы (1), Стиль жизни / Спорт (1)

| # | Статус | Текст | Дата (стр.) | Дата (лента) | Автор | Заголовок |
|---|---|---|---|---|---|---|
| 1 | 200 | 1507 | 2026-12-21 | Mon, 21 Dec 2026 00:00:00 | Сергей Пахомов | [Аудитория госканалов в мессенджере Max превысила 40 млн подписчиков](https://vedomosti.ru/technology/news/2026/12/21/1422160-auditoriya-goskanalov-v-max) |
| 2 | 200 | 2094 | 2026-12-20 | Sun, 20 Dec 2026 22:57:26 | Антон Потоков | [Суд в Иерусалиме возобновил рассмотрение уголовных дел против Нетаньях](https://vedomosti.ru/politics/news/2026/12/20/1422433-sud-vozobnovil-rassmotrenie) |
| 3 | 200 | 1842 | 2026-12-20 | Sun, 20 Dec 2026 22:20:01 | Антон Потоков | [Экс-президента Армении Кочаряна госпитализировали из СИЗО](https://vedomosti.ru/politics/news/2026/12/20/1422410-kocharyana-gospitalizirovali) |
| 4 | 200 | 1457 | 2026-12-20 | Sun, 20 Dec 2026 21:58:32 | Антон Потоков | [СМИ: Айзенкот на первой встрече с Трампом пообещает не вводить его в з](https://vedomosti.ru/politics/news/2026/12/20/1422408-aizenkot-na-vstreche-s-trampom) |
| 5 | 200 | 1295 | 2026-12-20 | Sun, 20 Dec 2026 21:41:47 | Антон Потоков | [Хуситы ударили по насосной станции саудовского нефтепровода «Восток – ](https://vedomosti.ru/politics/news/2026/12/20/1422407-husiti-udarili) |
| 6 | 200 | 759 | 2026-12-20 | Sun, 20 Dec 2026 21:20:54 | Антон Потоков | [Силы ПВО за день сбили 49 украинских дронов над пятью регионами России](https://vedomosti.ru/politics/news/2026/12/20/1422400-sbili-49-dronov) |
| 7 | 200 | 617 | 2026-12-20 | Sun, 20 Dec 2026 21:10:01 | Антон Потоков | [Перевозчик рассказал об отмене поездов из Крыма в Москву и Санкт-Петер](https://vedomosti.ru/business/news/2026/12/20/1422399-perevozchik-rasskazal) |
| 8 | 200 | 931 | 2026-12-20 | Sun, 20 Dec 2026 20:50:52 | Максим Цуланов | [Киргизия приостановит лицензию криптоброкера из санкционного списка ЕС](https://vedomosti.ru/investments/news/2026/12/20/1422397-kirgiziya-priostanovit-litsenziyu) |
| 9 | 200 | 491 | 2026-12-20 | Sun, 20 Dec 2026 20:26:21 | Антон Потоков | [Движение поездов по Крымскому мосту закрыто до завершения обследования](https://vedomosti.ru/society/news/2026/12/20/1422383-dvizhenie-poezdov-zakrito) |
| 10 | 200 | 869 | 2026-12-20 | Sun, 20 Dec 2026 19:58:49 | Антон Потоков | [Беспилотник атаковал нефтяной танкер в территориальных водах Ирака](https://vedomosti.ru/politics/news/2026/12/20/1422380-bespilotnik-atakoval-tanker) |
| 11 | 200 | 1409 | 2026-12-20 | Sun, 20 Dec 2026 19:33:49 | Максим Цуланов | [Сенаторам США запретили интимные отношения с подчиненными](https://vedomosti.ru/politics/news/2026/12/20/1422378-senatoram-zapretili) |
| 12 | 200 | 1245 | 2026-12-20 | Sun, 20 Dec 2026 19:03:35 | Антон Потоков | [Один человек погиб при стрельбе в ходе протестов в Бейруте](https://vedomosti.ru/politics/news/2026/12/20/1422377-odin-chelovek-pogib) |
| 13 | 200 | 1044 | 2026-12-20 | Sun, 20 Dec 2026 18:39:03 | Антон Потоков | [В Турции задержали двух человек, объявленных в розыск в России](https://vedomosti.ru/society/news/2026/12/20/1422376-v-turtsii-zaderzhali) |
| 14 | 200 | 1399 | 2026-12-20 | Sun, 20 Dec 2026 18:12:54 | Максим Цуланов | [Силуанов призвал не соглашаться на навязывание оплаты наличными в заве](https://vedomosti.ru/economics/news/2026/12/20/1422374-siluanov-prizval-ne-soglashatsya) |
| 15 | 200 | 918 | 2026-12-20 | Sun, 20 Dec 2026 18:03:57 | Ася Султанова | [Сенат США отклонил оборонный законопроект на $1,15 трлн](https://vedomosti.ru/politics/news/2026/12/20/1422375-senat-ssha-otklonil) |
| 16 | 200 | 1429 | 2026-12-20 | Sun, 20 Dec 2026 17:46:59 | Ася Султанова | [Кушнер: Вашингтон стремится снизить взаимные страхи Европы и России](https://vedomosti.ru/politics/news/2026/12/20/1422373-kushner-stremitsya-snizit) |
| 17 | 200 | 790 | 2026-12-20 | Sun, 20 Dec 2026 17:32:02 | Максим Цуланов | [По делу о пожаре в Butler задержали главу компании по проведению празд](https://vedomosti.ru/society/news/2026/12/20/1422372-po-delu-butler) |
| 18 | 200 | 1209 | 2026-12-20 | Sun, 20 Dec 2026 17:27:28 | Ася Султанова | [ЦСКА сообщил об увольнении главного тренера Игдисамова](https://vedomosti.ru/lifestyle/news/2026/12/20/1422371-ob-uvolnenii-igdisamova) |
| 19 | 200 | 1023 | 2026-12-20 | Sun, 20 Dec 2026 17:07:46 | Ася Султанова | [В Риме перенесли концерт хора Сретенского монастыря](https://vedomosti.ru/politics/news/2026/12/20/1422370-v-rime-perenesli) |
| 20 | 200 | 661 | 2026-12-20 | Sun, 20 Dec 2026 16:37:51 | Ася Султанова | [Хакеры похитили не менее 220 млн евро при кибератаке на Credit Mutuel ](https://vedomosti.ru/politics/news/2026/12/20/1422368-hakeri-pohitili-evro) |

## Коммерсантъ (`kommersant`)

- **Вердикт:** RSS, всё хорошо — лента https://www.kommersant.ru/RSS/news.xml, самый свежий материал 2026-12-21
- ⚠ в ленте только 3.6% материалов с главной — лента может быть неполной
- **Главная:** 200, ссылок на материалы 221 (свежих за 2 дн.: 0); **robots.txt:** 200, карты сайта: ['https://www.kommersant.ru/sitemaps/all_docs_sitemap.xml', 'https://www.kommersant.ru/sitemaps/index_sitemap.xml', 'https://www.kommersant.ru/sitemaps/news.xml', 'https://www.kommersant.ru/sitemaps/authors.xml', 'https://www.kommersant.ru/sitemaps/themes.xml']
- **Способ сбора:** rss https://www.kommersant.ru/RSS/news.xml; даты 2026-12-19 … 2026-12-21; авторов: 0
- **Что пробовали:**
  - rss `https://www.kommersant.ru/RSS/news.xml` → 200, items: 237, newest: 2026-12-21, homepage_overlap_pct: 3.6
  - rss `https://www.kommersant.ru/RSS/main.xml` → 200, items: 36, newest: 2026-12-21, homepage_overlap_pct: 14.9
- **Рубрики в ленте:** Мир (11), Новости (5), Происшествия (2), Медиа и Телеком (1), Индустрии (1)

| # | Статус | Текст | Дата (стр.) | Дата (лента) | Автор | Заголовок |
|---|---|---|---|---|---|---|
| 1 | 200 | 1534 | 2026-12-21 | Mon, 21 Dec 2026 03:55:37 |  | [Против главы Кембриджа выдвинули новые обвинения в домогательствах](https://kommersant.ru/doc/9204154) |
| 2 | 200 | 810 | 2026-12-21 | Mon, 21 Dec 2026 03:32:14 |  | [Хуситы атаковали порт Джизан в Саудовской Аравии](https://kommersant.ru/doc/9204152) |
| 3 | 200 | 1312 | 2026-12-21 | Mon, 21 Dec 2026 03:24:30 |  | [При взрыве завода под Белградом были разрушены почти 200 домов](https://kommersant.ru/doc/9204150) |
| 4 | 200 | 1141 | 2026-12-21 | Mon, 21 Dec 2026 03:10:52 |  | [Премьер Ливана предложил провести референдум о разоружении «Хезболлы»](https://kommersant.ru/doc/9204149) |
| 5 | 200 | 1141 | 2026-12-20 | Mon, 21 Dec 2026 02:49:45 |  | [Глава Microsoft предупредил о «вечном налоге» на киберзащиту из-за ИИ](https://kommersant.ru/doc/9204148) |
| 6 | 200 | 761 | 2026-12-20 | Mon, 21 Dec 2026 02:32:40 |  | [Посольство РФ сообщило о переговорах по возобновлению прямых рейсов в ](https://kommersant.ru/doc/9204142) |
| 7 | 200 | 942 | 2026-12-20 | Mon, 21 Dec 2026 02:17:11 |  | [Сенатор потребовал согласовать возможную операцию США на Кубе с Конгре](https://kommersant.ru/doc/9204144) |
| 8 | 200 | 1215 | 2026-12-20 | Mon, 21 Dec 2026 02:09:01 |  | [В Израиле возобновились слушания по коррупционным делам Нетаньяху](https://kommersant.ru/doc/9204138) |
| 9 | 200 | 1451 | 2026-12-20 | Mon, 21 Dec 2026 02:03:55 |  | [Однопартийцы Бёрнема выступили против его планов упразднить Палату лор](https://kommersant.ru/doc/9204143) |
| 10 | 200 | 1190 | 2026-12-20 | Mon, 21 Dec 2026 01:57:33 |  | [На конференции «Итоги большого электорального цикла» обсудили тренды в](https://kommersant.ru/doc/9204110) |
| 11 | 200 | 1347 | 2026-12-20 | Mon, 21 Dec 2026 01:56:52 |  | [Депутаты Госдумы предложили идеи для сплочения народов России](https://kommersant.ru/doc/9204112) |
| 12 | 200 | 940 | 2026-12-20 | Mon, 21 Dec 2026 01:56:06 |  | [Закрытие Ормузского пролива и дефицит топлива ускорили инфляцию в 150 ](https://kommersant.ru/doc/9204109) |
| 13 | 200 | 1161 | 2026-12-20 | Mon, 21 Dec 2026 01:55:25 |  | [Аналитики Альфа-банка назвали возможные причины ослабления рубля в 202](https://kommersant.ru/doc/9204103) |
| 14 | 200 | 857 | 2026-12-20 | Mon, 21 Dec 2026 01:39:52 |  | [Президент Бразилии назвал церемонию встречи Трампа на G20 безумием и л](https://kommersant.ru/doc/9204139) |
| 15 | 200 | 520 | 2026-12-20 | Mon, 21 Dec 2026 01:19:39 |  | [Украинский военный Ил-76 перелетел из Братиславы в Стамбул](https://kommersant.ru/doc/9204137) |
| 16 | 200 | 712 | 2026-12-20 | Mon, 21 Dec 2026 01:01:36 |  | [SpaceX отменила испытания ракеты Starship из-за утечки топлива](https://kommersant.ru/doc/9204136) |
| 17 | 200 | 1406 | 2026-12-20 | Mon, 21 Dec 2026 00:31:08 |  | [Politico: Вэнс намерен баллотироваться в президенты США в 2028 году](https://kommersant.ru/doc/9204133) |
| 18 | 200 | 614 | 2026-12-20 | Mon, 21 Dec 2026 00:15:30 |  | [Директора и главного инженера химзавода задержали в Гатчине после взры](https://kommersant.ru/doc/9204135) |
| 19 | 200 | 1178 | 2026-12-20 | Mon, 21 Dec 2026 00:01:16 |  | [Индекс деловой активности RSBI опустился с 53,4 до 48,9 пункта](https://kommersant.ru/doc/9204107) |
| 20 | 200 | 962 | 2026-12-20 | Sun, 20 Dec 2026 23:45:42 |  | [Пассажирам задержанных поездов в Крым предложат разместиться в Анапе](https://kommersant.ru/doc/9204116) |
