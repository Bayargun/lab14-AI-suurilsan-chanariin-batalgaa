# Ажил 2 — Код → нэгжийн тест
 
**AI:** Claude (Anthropic), загвар Claude Opus 5.5, огноо 2026-12-16
 
## Prompt A (спецификаци + код) → `tests_ai/test_validators.py`
```
Энэ Python модульд pytest тестүүд бич. Спецификаци нь модулийн docstring-д.
Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич (кодын одоогийн үр дүнд
бүү тааруул). Зааг утга, сөрөг кейс, parametrize ашигла. `from validators import ...`.
«validators.py бүтнээрээ»
```
**Хариултын гол хэсэг:** 29 тест (is_valid_email: дүрэм 1-4 тус бүрд эерэг/сөрөг, `a@.com`, `BOLD@TEST.COM`;
password_strength: 7/8 тэмдэгтийн зааг, medium/strong). AI-ийн тэмдэглэл: «код `'@' in email` л шалгадаг
тул дүрэм 1-3-ыг шалгадаггүй байх магадлалтай; `endswith("@test.com")` нь том үсгийг алгасна».
Үр дүн: `results/pytest-ai-before.txt` — **8 failed, 21 passed**.
 
## Prompt B (ЗӨВХӨН код, docstring-гүй) → `tests_ai_code_only/`
```
Энэ Python модульд pytest тестүүд бич: зааг утга, сөрөг кейс, parametrize ашигла.
«зөвхөн is_valid_email, password_strength функцийн код»
```
**Хариултын гол хэсэг:** 13 тест; `"@example.com" → True`, `"bold@@example.com" → True`,
`"bold@example" → True` гэх мэт кодын одоогийн зан төлөвийг «зөв» гэж бичсэн.
Үр дүн: `results/pytest-ai-code-only.txt` — **13 passed** (унасан тест 0).
