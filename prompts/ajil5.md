# Ажил 5б — Өгөгдлийн чанарын дүрэм: AI-тай харьцуулалт

- **AI:** Claude (Anthropic), загвар `claude-opus-5-5` (Claude Opus 5.5)
- **Огноо:** 2026-12-17
- Өгөгдөл бүрэн зохиомол (DATA_DICTIONARY.md: "Бүх утга ЗОХИОМОЛ") тул AI-д өгсөн.
- Өөрийн дүрмүүдийг (`check_staff.py`) ЭХЛЭЭД бичиж дууссаны дараа AI-аас асуув.

## Prompt

```
Доорх өгөгдлийн толь (DATA_DICTIONARY.md) болон staff.csv-ийн толгой + эхний 10 мөрийг
уншаад өгөгдлийн чанарын шалгах дүрмүүдийн жагсаалт гарга. Дүрэм бүрд ISO/IEC 25012-ийн
хэмжүүр (Uniqueness, Completeness, Validity, Consistency, Accuracy, Timeliness)-ийг заа.

<DATA_DICTIONARY.md бүтэн>
<staff.csv: толгой мөр + 2-11-р мөр>
```

## AI-ийн хариулт (гол хэсэг)

> | # | Дүрэм | Хэмжүүр |
> |---|---|---|
> | 1 | `staff_id` давхардахгүй (primary key) | Uniqueness |
> | 2 | Бүх талбараараа ижил мөр байхгүй | Uniqueness |
> | 3 | Заавал талбарууд хоосон биш; `-`, `0`, `мэдээлэл байхгүй` орлуулагчийг хоосонд тооцно | Completeness |
> | 4 | `staff_id` нь `S` + 5 орон | Validity |
> | 5 | `email` нь `локал@домэйн.tld` хэлбэртэй | Validity |
> | 6 | `email` домэйн нь байгууллагын `example.edu` байх | Validity |
> | 7 | `email`-ийн локал хэсэг `нэр.овгийн_эхний_үсэг` хэлбэртэй (жишээ: oyuunchimeg.m) | Consistency |
> | 8 | `ext_phone` яг 4 орон, давхардахгүй | Validity / Uniqueness |
> | 9 | `room` 3 орон + сонголтот кирилл үсэг | Validity |
> | 10 | `hire_date`, `updated_at` нь `YYYY-MM-DD` | Validity |
> | 11 | `hire_date` ≤ 2026-09-01 | Validity |
> | 12 | `updated_at` ≥ `hire_date` | Consistency |
> | 13 | `updated_at` < 2024-09-01 бол хуучирсан | Timeliness |
> | 14 | `unit_id` units.csv-д байх, `unit_name` түүнтэй таарах | Accuracy |
> | 15 | `job_title`, `education` нь хяналттай жагсаалтаас | Consistency |
> | 16 | `Профессор`, `Дэд профессор` бол `education = Доктор` байх | Accuracy |
> | 17 | `lastname`, `firstname` нь зөвхөн кирилл үсэг, илүү зайгүй | Validity |
> | 18 | `staff_id` дараалсан (S10001, S10002, …) цоорхойгүй | Completeness |
>
> Эхний 10 мөрөнд зөрчил харагдахгүй байна.
