       identification division.
       program-id. POSTBATCH.
       data division.
       working-storage section.
           copy LEDGER.
       procedure division.
           call "UPDATEBAL"
           goback.
