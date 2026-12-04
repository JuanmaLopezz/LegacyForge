      * IBM i 7.5. Ejemplo sin ejecutar. Dos PF de prueba distintos
      * con registros de 100 bytes. Salida nueva por ejecucion.
      * Ante error, aislar la salida parcial antes de reintentar.
      * Este ejemplo de E/S nativa no implementa una transaccion.
       identification division.
       program-id. LFBATCH.
       environment division.
       input-output section.
       file-control.
           select entrada assign to database-LFENT
               organization is sequential file status is fs-in.
           select salida assign to database-LFSAL
               organization is sequential file status is fs-out.
       data division.
       file section.
       fd entrada.
       01 fila-in pic x(100).
       fd salida.
       01 fila-out pic x(100).
       working-storage section.
       01 fs-in pic xx.
       01 fs-out pic xx.
       01 rc-final pic 99 value zero.
       procedure division.
           open input entrada
           if fs-in not = "00"
               move 12 to return-code
               goback
           end-if
           open output salida
           if fs-out = "00"
               perform until fs-in = "10" or rc-final > 0
                   read entrada
                   evaluate fs-in
                     when "00"
                       write fila-out from fila-in
                       if fs-out not = "00"
                           move 12 to rc-final
                       end-if
                     when "10" continue
                     when other move 12 to rc-final
                   end-evaluate
               end-perform
               close salida
               if fs-out not = "00" move 12 to rc-final end-if
           else
               move 12 to rc-final
           end-if
           close entrada
           if fs-in not = "00" move 12 to rc-final end-if
           move rc-final to return-code
           goback.
