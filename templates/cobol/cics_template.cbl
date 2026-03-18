      *----------------------------------------------------------------*
      * PROGRAMA : XXXXXXXX                                          *
      * TRANSID  : XXXX                                              *
      * SISTEMA  : XXXXXXXXXXXXXXXX                                  *
      * FUNCION  : XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX  *
      * AUTOR    : [PROGRAMADOR CICS]                                *
      * FECHA    : YYYY-MM-DD                                        *
      * VERSION  : 1.0                                               *
      *----------------------------------------------------------------*
      * COMMAREA : XXXXXXXXCPY  LONGITUD: XXXXX BYTES                 *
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

      *----------------------------------------------------------------*
       DATA DIVISION.
       WORKING-STORAGE SECTION.
      *-- SQL AREA ----------------------------------------------------*
           EXEC SQL INCLUDE SQLCA END-EXEC.

      *-- CICS RESPONSE -----------------------------------------------*
       01  WS-CICS-RESPONSE.
           05  WS-RESP                     PIC S9(8) COMP VALUE ZEROS.
           05  WS-RESP2                    PIC S9(8) COMP VALUE ZEROS.

      *-- EIBAID VALUES -----------------------------------------------*
       01  WS-TECLAS.
           88  TECLA-ENTER                 VALUE DFHENTER.
           88  TECLA-PF3                   VALUE DFHPF3.
           88  TECLA-PF12                  VALUE DFHPF12.
           88  TECLA-CLEAR                 VALUE DFHCLEAR.

      *-- FIRST-TIME FLAG ---------------------------------------------*
       01  WS-FLAGS.
           05  SW-PRIMERA-VEZ              PIC X VALUE 'S'.
               88  PRIMERA-VEZ             VALUE 'S'.
               88  NO-PRIMERA-VEZ          VALUE 'N'.

      *-- MENSAJE -----------------------------------------------------*
       01  WS-MENSAJE                      PIC X(79) VALUE SPACES.

      *-- HOST VARIABLES DB2 ------------------------------------------*
       01  WS-DB2-VARS.
           05  WS-SQLCODE-SAVE             PIC S9(9) COMP VALUE ZEROS.

      *-- LONGITUD COMMAREA -------------------------------------------*
       01  WS-LEN-COMMAREA                 PIC S9(4) COMP VALUE +XXXXX.

      *----------------------------------------------------------------*
       LINKAGE SECTION.
      *-- DFHCOMMAREA -------------------------------------------------*
      *    EXEC CICS ADDRESS COMMAREA(WS-COMMAREA-PTR) END-EXEC
           COPY XXXXXXXXCPY.            *> COPYBOOK DE COMMAREA

      *----------------------------------------------------------------*
       PROCEDURE DIVISION.
      *----------------------------------------------------------------*
       0000-MAIN.
           EVALUATE TRUE
               WHEN EIBCALEN = ZEROS
                   PERFORM 1000-PRIMERA-VEZ
               WHEN OTHER
                   PERFORM 2000-PROCESAR-TECLA
           END-EVALUATE

           PERFORM 9000-RETURN-TRANS.

      *----------------------------------------------------------------*
       1000-PRIMERA-VEZ.
      *    Inicialización en el primer acceso a la transacción
           INITIALIZE LS-COMMAREA
           PERFORM 1100-MOSTRAR-MAPA.

       1000-PRIMERA-VEZ-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       1100-MOSTRAR-MAPA.
           EXEC CICS SEND MAP('MAPANOMB')
                         MAPSET('MAPSNOMB')
                         ERASE
                         RESP(WS-RESP)
                         RESP2(WS-RESP2)
           END-EXEC

           PERFORM 8000-VERIFICAR-RESP.

       1100-MOSTRAR-MAPA-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       2000-PROCESAR-TECLA.
           EXEC CICS RECEIVE MAP('MAPANOMB')
                             MAPSET('MAPSNOMB')
                             RESP(WS-RESP)
                             RESP2(WS-RESP2)
           END-EXEC

           PERFORM 8000-VERIFICAR-RESP

           EVALUATE TRUE
               WHEN TECLA-PF3 OR TECLA-PF12
                   PERFORM 9800-SALIR
               WHEN TECLA-ENTER
                   PERFORM 3000-LOGICA-NEGOCIO
               WHEN OTHER
                   MOVE 'TECLA NO VALIDA' TO WS-MENSAJE
                   PERFORM 1100-MOSTRAR-MAPA
           END-EVALUATE.

       2000-PROCESAR-TECLA-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       3000-LOGICA-NEGOCIO.
      *    TODO: implementar lógica de negocio aquí
           CONTINUE.

       3000-LOGICA-NEGOCIO-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       8000-VERIFICAR-RESP.
           EVALUATE TRUE
               WHEN WS-RESP = DFHRESP(NORMAL)
                   CONTINUE
               WHEN WS-RESP = DFHRESP(NOTFND)
                   MOVE 'REGISTRO NO ENCONTRADO' TO WS-MENSAJE
               WHEN WS-RESP = DFHRESP(MAPFAIL)
                   CONTINUE
               WHEN OTHER
                   MOVE WS-RESP  TO WS-SQLCODE-SAVE
                   PERFORM 9900-ABEND-CICS
           END-EVALUATE.

       8000-VERIFICAR-RESP-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       9000-RETURN-TRANS.
           EXEC CICS RETURN TRANSID(EIBTRNID)
                            COMMAREA(LS-COMMAREA)
                            LENGTH(WS-LEN-COMMAREA)
                            RESP(WS-RESP)
                            RESP2(WS-RESP2)
           END-EXEC.

       9000-RETURN-TRANS-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       9800-SALIR.
           EXEC CICS SEND TEXT
                         FROM(WS-MENSAJE)
                         ERASE
           END-EXEC
           EXEC CICS RETURN END-EXEC.

       9800-SALIR-EXIT.
           EXIT.

      *----------------------------------------------------------------*
       9900-ABEND-CICS.
           DISPLAY '*** CICS ABEND ***'
           DISPLAY 'RESP : ' WS-RESP
           DISPLAY 'RESP2: ' WS-RESP2
           EXEC CICS ABEND ABCODE('XABN') END-EXEC.

       9900-ABEND-CICS-EXIT.
           EXIT.
