/************************************************************/
/* PROGRAMA CL  : XXXXXXXXCMP                               */
/* SISTEMA      : XXXXXXXXXXXXXXXX                          */
/* FUNCION      : COMPILACION DEL PROGRAMA COBOL XXXXXXXX  */
/* AUTOR        : [PROGRAMADOR CL]                          */
/* FECHA        : YYYY-MM-DD                                */
/* VERSION      : 1.0                                       */
/* COMPILAR CON : CRTCLPGM PGM(XXXOBJ/XXXXXXXXCMP)         */
/*                SRCFILE(XXXSRC/QCLLESRC)                  */
/*                SRCMBR(XXXXXXXXCMP)                       */
/************************************************************/
/* USO:                                                     */
/*   CALL PGM(XXXOBJ/XXXXXXXXCMP)                           */
/*        PARM('BJMDEVSRC' 'BJMDEVOBJ' 'XXXXXXXX' '1')     */
/* PARAMETROS:                                              */
/*   &SRCLIB  - Biblioteca de fuentes                       */
/*   &OBJLIB  - Biblioteca de objetos destino               */
/*   &PGMNAME - Nombre del programa a compilar              */
/*   &USASQL  - 1=CRTSQLCBLI (con SQL) 0=CRTBNDCBL        */
/************************************************************/
PGM        PARM(&SRCLIB &OBJLIB &PGMNAME &USASQL)

/************************************************************/
/* DECLARACION DE VARIABLES                                 */
/************************************************************/
    DCL        VAR(&SRCLIB)   TYPE(*CHAR) LEN(10)
    DCL        VAR(&OBJLIB)   TYPE(*CHAR) LEN(10)
    DCL        VAR(&PGMNAME)  TYPE(*CHAR) LEN(10)
    DCL        VAR(&USASQL)   TYPE(*CHAR) LEN(1)
    DCL        VAR(&MSGDTA)   TYPE(*CHAR) LEN(200)
    DCL        VAR(&MSGID)    TYPE(*CHAR) LEN(7)

/************************************************************/
/* MONITOR GLOBAL DE ERRORES                                */
/************************************************************/
    MONMSG     MSGID(CPF0000 MCH0000) EXEC(GOTO CMDLBL(ERROR))

/************************************************************/
/* BORRAR OBJETO EXISTENTE (si aplica)                      */
/************************************************************/
    DLTPGM     PGM(&OBJLIB/&PGMNAME)
    MONMSG     MSGID(CPF2105)              /* Ignorar si no existe */

/************************************************************/
/* COMPILACION ILE COBOL CON SQL EMBEBIDO                   */
/************************************************************/
    IF         COND(&USASQL *EQ '1') THEN(DO)
        CRTSQLCBLI OBJ(&OBJLIB/&PGMNAME) +
                   SRCFILE(&SRCLIB/QCBLLESRC) +
                   SRCMBR(&PGMNAME) +
                   COMMIT(*NONE) +
                   OBJTYPE(*PGM) +
                   TGTRLS(*CURRENT) +
                   DBGVIEW(*SOURCE) +
                   CLOSQLCSR(*ENDMOD) +
                   DATFMT(*ISO) +
                   DATSEP('-') +
                   OUTPUT(*PRINT) +
                   TOSRCFILE(*NONE)
        MONMSG     MSGID(CPF0000) EXEC(GOTO CMDLBL(ERROR))
    ENDDO

/************************************************************/
/* COMPILACION ILE COBOL SIN SQL                            */
/************************************************************/
    IF         COND(&USASQL *EQ '0') THEN(DO)
        CRTBNDCBL  PGM(&OBJLIB/&PGMNAME) +
                   SRCFILE(&SRCLIB/QCBLLESRC) +
                   SRCMBR(&PGMNAME) +
                   DBGVIEW(*SOURCE) +
                   TGTRLS(*CURRENT) +
                   ACTGRP(*CALLER) +
                   OPTIMIZE(*FULL) +
                   OUTPUT(*PRINT)
        MONMSG     MSGID(CPF0000) EXEC(GOTO CMDLBL(ERROR))
    ENDDO

/************************************************************/
/* MENSAJE DE EXITO                                         */
/************************************************************/
    SNDPGMMSG  MSG('Compilacion de ' *CAT &PGMNAME *CAT +
                   ' en ' *CAT &OBJLIB *CAT ' OK') +
               MSGTYPE(*INFO)
    GOTO       CMDLBL(FIN)

/************************************************************/
/* TRATAMIENTO DE ERROR                                     */
/************************************************************/
ERROR:
    RCVMSG     MSGTYPE(*EXCP) MSGDTA(&MSGDTA) MSGID(&MSGID)
    SNDPGMMSG  MSGID(CPF9898) MSGF(QCPFMSG) +
               MSGDTA('ERROR COMPILACION ' *CAT &PGMNAME *CAT +
                      ': ' *CAT &MSGID *CAT ' ' *CAT &MSGDTA) +
               MSGTYPE(*ESCAPE)

FIN:
    ENDPGM
