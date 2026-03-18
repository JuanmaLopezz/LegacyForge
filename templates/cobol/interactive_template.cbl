      *----------------------------------------------------------------*
      * PROGRAMA : XXXXXXXX                                          *
      * SISTEMA  : XXXXXXXXXXXXXXXX                                  *
      * FUNCION  : XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX  *
      * AUTOR    : [PROGRAMADOR BATCH]                               *
      * FECHA    : YYYY-MM-DD                                        *
      * VERSION  : 1.0                                               *
      * COMPILA  : CRTBNDCBL PGM(XXXOBJ/XXXXXXXX)                   *
      *            SRCFILE(XXXSRC/QCBLLESRC) SRCMBR(XXXXXXXX)       *
      * DSPF     : XXXOBJ/XXXXXXDSPF  (compilar con CRTDSPF)        *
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
      *    Display file: ASSIGN TO FORMATFILE-<nombre en DDS>
           SELECT PANTALLA
               ASSIGN TO FORMATFILE-XXXXXXDSPF
               FILE STATUS IS WS-FS-PANTALLA.

      *----------------------------------------------------------------*
       DATA DIVISION.
       FILE SECTION.
       FD  PANTALLA.

      *-- FORMATO DE PANTALLA (definido en DDS, incluido con COPY) ---*
       01  FORMATO-PANTALLA.
           COPY XXXXXXCPY.               *> COPYBOOK del display file

      *----------------------------------------------------------------*
       WORKING-STORAGE SECTION.
      *-- SQL AREA (si aplica) ----------------------------------------*
           EXEC SQL INCLUDE SQLCA END-EXEC.

      *-- FILE STATUS -------------------------------------------------*
       01  WS-FS-PANTALLA                  PIC XX VALUE SPACES.

      *-- TECLAS FUNCIONALES (AID bytes IBM i) ------------------------*
       01  WS-TECLAS.
           05  WS-AID                      PIC X VALUE SPACES.
               88  TECLA-ENTER             VALUE X'F1'.
               88  TECLA-F3                VALUE X'33'.
               88  TECLA-F12               VALUE X'3C'.

      *-- SWITCHES ----------------------------------------------------*
       01  WS-SWITCHES.
           05  SW-SALIR                    PIC X VALUE 'N'.
               88  SALIR                   VALUE 'S'.
               88  NO-SALIR                VALUE 'N'.

      *-- MENSAJE DE PANTALLA -----------------------------------------*
       01  WS-MENSAJE                      PIC X(79) VALUE SPACES.

      *-- DB2 HOST VARIABLES ------------------------------------------*
       01  WS-DB2-VARS.
           05  WS-SQLCODE-SAVE             PIC S9(9) COMP VALUE ZEROS.

      *-- CODIGO DE RETORNO -------------------------------------------*
       01  WS-RETURN-CODE                  PIC S9(4) COMP VALUE ZEROS.

      *----------------------------------------------------------------*
       PROCEDURE DIVISION.
      *----------------------------------------------------------------*
       0000-MAIN.
           PERFORM 1000-INICIALIZAR
           PERFORM 2000-CICLO-PANTALLA
               UNTIL SALIR
           PERFORM 9800-FINALIZAR
           MOVE WS-RETURN-CODE TO RETURN-CODE
           STOP RUN.

      *----------------------------------------------------------------*
       1000-INICIALIZAR.
           OPEN I-O PANTALLA

           EVALUATE WS-FS-PANTALLA
               WHEN '00'   CONTINUE
               WHEN OTHER
                   MOVE 'ERROR APERTURA DISPLAY FILE' TO WS-MENSAJE
                   MOVE 12 TO WS-RETURN-CODE
                   PERFORM 9900-ABEND
           END-EVALUATE.

       1000-INICIALIZAR-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       2000-CICLO-PANTALLA.
      *    EXFMT = WRITE + READ combinados (envía pantalla y espera)
           MOVE SPACES TO WS-MENSAJE

           EXEC SQL COMMIT END-EXEC       *> Liberar bloqueos antes

           WRITE FORMATO-PANTALLA         *> Mostrar pantalla
           READ  PANTALLA                 *> Leer respuesta usuario

           EVALUATE WS-FS-PANTALLA
               WHEN '00'   CONTINUE
               WHEN OTHER
                   MOVE 'ERROR LECTURA PANTALLA' TO WS-MENSAJE
                   PERFORM 9900-ABEND
           END-EVALUATE

      *    Determinar tecla pulsada (AID byte en primer byte del formato)
           EVALUATE TRUE
               WHEN TECLA-F3 OR TECLA-F12
                   SET SALIR TO TRUE
               WHEN TECLA-ENTER
                   PERFORM 3000-LOGICA-NEGOCIO
               WHEN OTHER
                   MOVE 'TECLA NO VALIDA — USE ENTER, F3 O F12'
                       TO WS-MENSAJE
           END-EVALUATE.

       2000-CICLO-PANTALLA-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       3000-LOGICA-NEGOCIO.
      *    TODO: implementar lógica de negocio aquí
           CONTINUE.

       3000-LOGICA-NEGOCIO-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       9800-FINALIZAR.
           CLOSE PANTALLA.

       9800-FINALIZAR-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       9900-ABEND.
           DISPLAY '*** FIN ANORMAL CONTROLADO ***'
           DISPLAY 'MENSAJE: ' WS-MENSAJE
           DISPLAY 'RC     : ' WS-RETURN-CODE

           EXEC SQL ROLLBACK END-EXEC

           CLOSE PANTALLA

           MOVE WS-RETURN-CODE TO RETURN-CODE
           STOP RUN.

       9900-ABEND-EXIT.
           EXIT.
