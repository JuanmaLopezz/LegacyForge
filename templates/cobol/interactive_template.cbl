      * IBM i 7.5. Ejemplo sin ejecutar. Requiere DSPF LFDSPF,
      * formato LFSCREEN y COPY apropiado generado desde DDS.
      * Un intercambio por llamada. El llamador gestiona el ciclo.
       identification division.
       program-id. LFSCREENIO.
       environment division.
       input-output section.
       file-control.
           select panel assign to workstation-LFDSPF
               organization is transaction
               file status is ws-status.
       data division.
       file section.
       fd panel.
       01 panel-record.
          copy DDS-ALL-FORMATS of LFDSPF.
       working-storage section.
       01 ws-status pic xx.
       procedure division.
           open i-o panel
           if ws-status not = "00"
               move 12 to return-code
               goback
           end-if
           write panel-record format is "LFSCREEN"
           if ws-status = "00"
               read panel format is "LFSCREEN"
           end-if
           if ws-status not = "00"
               move 12 to return-code
           else
               move 0 to return-code
           end-if
           close panel
           if ws-status not = "00" move 12 to return-code end-if
           goback.
