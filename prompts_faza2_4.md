[KONTEKST]
Docelowo system ma integrować się z LinkedIn i HRIS. Na tym etapie chcemy tylko przygotować
miejsce w profilu użytkownika na dane zewnętrzne i udokumentować API.

[PLIKI DO ODCZYTU]
- db.py (sprawdź master_career_profile)

[ZADANIE]
1. Sprawdź, czy master_career_profile ma pola na:
   - linkedin_id / linkedin_url
   - external_hr_id
   - external_profile_data (JSON)
   Jeśli nie ma, NIE dodawaj kolumn bez zgody – zamiast tego przygotuj migrację,
   którą użytkownik będzie mógł zatwierdzić.
2. Dodaj do db.py funkcję:
   def update_external_profile_data(profile_id, linkedin_url=None, external_hr_id=None, extra_data=None) -> bool
   (jeśli pola istnieją).
3. Utwórz plik `integrations_notes.md` z opisem:
   - jak włączyć LinkedIn OAuth (r_liteprofile, r_emailaddress),
   - jak pobrać podstawowe dane z /v2/me,
   - co jest potrzebne do integracji HRIS (Apideck / BambooHR / Personio),
   - jak bezpiecznie przechowywać access tokeny.
4. Zaktualizuj DOKUMENTACJA.md.

[DO NOT]
- Nie implementuj OAuth – tylko opisz.
- Nie modyfikuj .env.

[STOP-WARUNEK]
Jeśli nie masz pól na dane zewnętrzne – zgłoś to jako rekomendację migracji, nie wykonuj.

[KRYTERIUM AKCEPTACJI]
Plik integrations_notes.md istnieje i zawiera poprawny opis. pytest zielony.
