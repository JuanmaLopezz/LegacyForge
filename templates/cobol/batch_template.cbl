      *----------------------------------------------------------------*
      * PROGRAMA : XXXXXXXX                                          *
      * SISTEMA  : XXXXXXXXXXXXXXXX                                  *
      * FUNCION  : XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX  *
      * AUTOR    : [PROGRAMADOR BATCH]                               *
      * FECHA    : YYYY-MM-DD                                        *
      * VERSION  : 1.0                                               *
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
       SOURCE-COMPUTER. IBM-MAINFRAME.
       OBJECT-COMPUTER. IBM-MAINFRAME.

       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FICHERO-ENTRADA
               ASSIGN TO INFILE
               ORGANIZATION IS SEQUENTIAL
               ACCESS MODE  IS SEQUENTIAL
               FILE STATUS  IS WS-FS-ENTRADA.

           SELECT FICHERO-SALIDA
               ASSIGN TO OUTFILE
               ORGANIZATION IS SEQUENTIAL
               ACCESS MODE  IS SEQUENTIAL
               FILE STATUS  IS WS-FS-SALIDA.

      *----------------------------------------------------------------*
       DATA DIVISION.
       FILE SECTION.
       FD  FICHERO-ENTRADA
           RECORDING MODE IS F
           BLOCK CONTAINS 0 RECORDS
           RECORD CONTAINS 100 CHARACTERS.
       01  IN-REGISTRO                     PIC X(100).

       FD  FICHERO-SALIDA
           RECORDING MODE IS F
           BLOCK CONTAINS 0 RECORDS
           RECORD CONTAINS 100 CHARACTERS.
       01  OUT-REGISTRO                    PIC X(100).

      *----------------------------------------------------------------*
       WORKING-STORAGE SECTION.
      *-- SQL AREA ----------------------------------------------------*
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

      *-- CODIGO DE RETORNO -------------------------------------------*
       01  WS-RETURN-CODE                  PIC S9(4) COMP VALUE ZEROS.

      *-- DB2 HOST VARIABLES ------------------------------------------*
       01  WS-DB2-VARS.
           05  WS-SQLCODE-SAVE             PIC S9(9) COMP VALUE ZEROS.

      *-- ABEND -------------------------------------------------------*
       01  WS-ABEND-CODE                   PIC S9(9) COMP VALUE 4096.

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
           STOP RUN.

      *----------------------------------------------------------------*
       1000-INICIALIZAR.
           OPEN INPUT  FICHERO-ENTRADA
           OPEN OUTPUT FICHERO-SALIDA

           IF WS-FS-ENTRADA NOT = '00'
               MOVE 'ERROR APERTURA FICHERO ENTRADA' TO WS-MENSAJE
               MOVE WS-FS-ENTRADA TO WS-RETURN-CODE
               PERFORM 9900-ABEND
           END-IF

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

           IF WS-FS-ENTRADA NOT = '00'
              AND WS-FS-ENTRADA NOT = '10'
               MOVE 'ERROR LECTURA FICHERO ENTRADA' TO WS-MENSAJE
               MOVE 8 TO WS-RETURN-CODE
               PERFORM 9900-ABEND
           END-IF.

       2000-LEER-ENTRADA-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       3000-PROCESAR.
      *    TODO: implementar lógica de negocio aquí
           PERFORM 2000-LEER-ENTRADA.

       3000-PROCESAR-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       9800-FINALIZAR.
           CLOSE FICHERO-ENTRADA
           CLOSE FICHERO-SALIDA

           DISPLAY 'REGISTROS LEIDOS  : ' WN-REGISTROS-LEIDOS
           DISPLAY 'REGISTROS ESCRITOS: ' WN-REGISTROS-ESCRITOS
           DISPLAY 'REGISTROS ERROR   : ' WN-REGISTROS-ERROR

           MOVE WS-RETURN-CODE TO RETURN-CODE.

       9800-FINALIZAR-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       9900-ABEND.
           DISPLAY '*** ABEND CONTROLADO ***'
           DISPLAY 'MENSAJE: ' WS-MENSAJE
           DISPLAY 'RC     : ' WS-RETURN-CODE
           CLOSE FICHERO-ENTRADA
           CLOSE FICHERO-SALIDA
           CALL 'ILBOABN0' USING WS-ABEND-CODE.

       9900-ABEND-EXIT.
           EXIT.
