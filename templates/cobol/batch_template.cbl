      *----------------------------------------------------------------*
      * PROGRAMA : XXXXXXXX                                          *
      * SISTEMA  : XXXXXXXXXXXXXXXX                                  *
      * FUNCION  : XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX  *
      * AUTOR    : [PROGRAMADOR BATCH]                               *
      * FECHA    : YYYY-MM-DD                                        *
      * VERSION  : 1.0                                               *
      * COMPILA  : CRTSQLCBLI OBJ(XXXOBJ/XXXXXXXX)                  *
      *            SRCFILE(XXXSRC/QCBLLESRC) SRCMBR(XXXXXXXX)       *
      *----------------------------------------------------------------*
      * MODIFICACIONES:                                              *
      * FECHA       AUTOR         DESCRIPCION                        *
      * ----------- ------------- ---------------------------------- *
      *----------------------------------------------------------------*
       IDENTIFICATION DIVISION.
       PROGRAM-ID.    XXXXXXXX.
       AUTHOR.        AGENCIA-COBOL-DB2.
       DATE-WRITTEN.  YYYY-MM-DD.

      *----------------------------------------------------------------*
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-ISERIES.
       OBJECT-COMPUTER. IBM-ISERIES.

       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FICHERO-ENTRADA
               ASSIGN TO DATABASE-PFENTRAD
               ORGANIZATION IS SEQUENTIAL
               ACCESS MODE  IS SEQUENTIAL
               FILE STATUS  IS WS-FS-ENTRADA.

           SELECT FICHERO-SALIDA
               ASSIGN TO DATABASE-PFENTSAL
               ORGANIZATION IS SEQUENTIAL
               ACCESS MODE  IS SEQUENTIAL
               FILE STATUS  IS WS-FS-SALIDA.

      *----------------------------------------------------------------*
       DATA DIVISION.
       FILE SECTION.
       FD  FICHERO-ENTRADA.
       01  IN-REGISTRO                     PIC X(100).

       FD  FICHERO-SALIDA.
       01  OUT-REGISTRO                    PIC X(100).

      *----------------------------------------------------------------*
       WORKING-STORAGE SECTION.
      *-- SQL AREA (SQLCA) --------------------------------------------*
           EXEC SQL INCLUDE SQLCA END-EXEC.

      *-- FILE STATUS -------------------------------------------------*
       01  WS-FILE-STATUS.
           05  WS-FS-ENTRADA               PIC XX VALUE SPACES.
           05  WS-FS-SALIDA                PIC XX VALUE SPACES.

      *-- SWITCHES ----------------------------------------------------*
       01  WS-SWITCHES.
           05  SW-FIN-ENTRADA              PIC X VALUE 'N'.
               88  FIN-ENTRADA             VALUE 'S'.
               88  NO-FIN-ENTRADA          VALUE 'N'.

      *-- CONTADORES --------------------------------------------------*
       01  WS-CONTADORES.
           05  WN-REGISTROS-LEIDOS         PIC 9(9) COMP VALUE ZEROS.
           05  WN-REGISTROS-ESCRITOS       PIC 9(9) COMP VALUE ZEROS.
           05  WN-REGISTROS-ERROR          PIC 9(9) COMP VALUE ZEROS.
           05  WN-CONTADOR-COMMIT          PIC 9(9) COMP VALUE ZEROS.
           05  WN-INTERVALO-COMMIT         PIC 9(9) COMP VALUE 1000.

      *-- CODIGO DE RETORNO -------------------------------------------*
       01  WS-RETURN-CODE                  PIC S9(4) COMP VALUE ZEROS.

      *-- DB2 HOST VARIABLES ------------------------------------------*
       01  WS-DB2-VARS.
           05  WS-SQLCODE-SAVE             PIC S9(9) COMP VALUE ZEROS.

      *-- MENSAJES ----------------------------------------------------*
       01  WS-MENSAJE                      PIC X(80) VALUE SPACES.

      *----------------------------------------------------------------*
       PROCEDURE DIVISION.
      *----------------------------------------------------------------*
       0000-MAIN.
           PERFORM 1000-INICIALIZAR
           PERFORM 2000-LEER-ENTRADA
           PERFORM 3000-PROCESAR
               UNTIL FIN-ENTRADA
           PERFORM 9800-FINALIZAR
           MOVE WS-RETURN-CODE TO RETURN-CODE
           STOP RUN.

      *----------------------------------------------------------------*
       1000-INICIALIZAR.
           OPEN INPUT  FICHERO-ENTRADA
           OPEN OUTPUT FICHERO-SALIDA

           EVALUATE WS-FS-ENTRADA
               WHEN '00'   CONTINUE
               WHEN OTHER
                   MOVE 'ERROR APERTURA FICHERO ENTRADA' TO WS-MENSAJE
                   MOVE 12 TO WS-RETURN-CODE
                   PERFORM 9900-ABEND
           END-EVALUATE

           EVALUATE WS-FS-SALIDA
               WHEN '00'   CONTINUE
               WHEN OTHER
                   MOVE 'ERROR APERTURA FICHERO SALIDA' TO WS-MENSAJE
                   MOVE 12 TO WS-RETURN-CODE
                   PERFORM 9900-ABEND
           END-EVALUATE

           PERFORM 2000-LEER-ENTRADA.

       1000-INICIALIZAR-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       2000-LEER-ENTRADA.
           READ FICHERO-ENTRADA
               AT END
                   SET FIN-ENTRADA TO TRUE
               NOT AT END
                   ADD 1 TO WN-REGISTROS-LEIDOS
           END-READ

           EVALUATE WS-FS-ENTRADA
               WHEN '00'   CONTINUE
               WHEN '10'   CONTINUE
               WHEN OTHER
                   MOVE 'ERROR LECTURA FICHERO ENTRADA' TO WS-MENSAJE
                   MOVE 8 TO WS-RETURN-CODE
                   PERFORM 9900-ABEND
           END-EVALUATE.

       2000-LEER-ENTRADA-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       3000-PROCESAR.
      *    TODO: implementar lógica de negocio aquí

           ADD 1 TO WN-CONTADOR-COMMIT
           IF WN-CONTADOR-COMMIT >= WN-INTERVALO-COMMIT
               EXEC SQL COMMIT END-EXEC
               EVALUATE TRUE
                   WHEN SQLCODE = 0   CONTINUE
                   WHEN OTHER         PERFORM 9000-DB2-ERROR
               END-EVALUATE
               MOVE 0 TO WN-CONTADOR-COMMIT
           END-IF

           PERFORM 2000-LEER-ENTRADA.

       3000-PROCESAR-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       9000-DB2-ERROR.
           MOVE SQLCODE TO WS-SQLCODE-SAVE
           MOVE 'ERROR DB2 — VER SQLCODE EN WS-SQLCODE-SAVE'
               TO WS-MENSAJE
           MOVE 12 TO WS-RETURN-CODE
           PERFORM 9900-ABEND.

       9000-DB2-ERROR-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       9800-FINALIZAR.
           EXEC SQL COMMIT END-EXEC

           CLOSE FICHERO-ENTRADA
           CLOSE FICHERO-SALIDA

           DISPLAY 'REGISTROS LEIDOS  : ' WN-REGISTROS-LEIDOS
           DISPLAY 'REGISTROS ESCRITOS: ' WN-REGISTROS-ESCRITOS
           DISPLAY 'REGISTROS ERROR   : ' WN-REGISTROS-ERROR.

       9800-FINALIZAR-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       9900-ABEND.
           DISPLAY '*** FIN ANORMAL CONTROLADO ***'
           DISPLAY 'MENSAJE: ' WS-MENSAJE
           DISPLAY 'RC     : ' WS-RETURN-CODE

           EXEC SQL ROLLBACK END-EXEC

           CLOSE FICHERO-ENTRADA
           CLOSE FICHERO-SALIDA

           MOVE WS-RETURN-CODE TO RETURN-CODE
           STOP RUN.

       9900-ABEND-EXIT.
           EXIT.
