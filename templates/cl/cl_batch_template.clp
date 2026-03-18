/************************************************************/
/* PROGRAMA CL  : XXXXXXXXEJC                               */
/* SISTEMA      : XXXXXXXXXXXXXXXX                          */
/* FUNCION      : LANZAMIENTO BATCH DEL PROGRAMA XXXXXXXX  */
/* AUTOR        : [PROGRAMADOR CL]                          */
/* FECHA        : YYYY-MM-DD                                */
/* VERSION      : 1.0                                       */
/* COMPILAR CON : CRTCLPGM PGM(XXXOBJ/XXXXXXXXEJC)         */
/*                SRCFILE(XXXSRC/QCLLESRC)                  */
/*                SRCMBR(XXXXXXXXEJC)                       */
/************************************************************/
/* PARAMETROS:                                              */
/*   &ENTORNO  - Entorno de ejecucion (DEV/TEST/PRE/PRO)   */
/************************************************************/
/* MODIFICACIONES:                                          */
/* FECHA       AUTOR         DESCRIPCION                    */
/* ----------- ------------- ------------------------------ */
/************************************************************/
PGM        PARM(&ENTORNO)

/************************************************************/
/* DECLARACION DE VARIABLES                                 */
/************************************************************/
    DCL        VAR(&ENTORNO)   TYPE(*CHAR) LEN(4)
    DCL        VAR(&OBJLIB)    TYPE(*CHAR) LEN(10)
    DCL        VAR(&DATLIB)    TYPE(*CHAR) LEN(10)
    DCL        VAR(&PGMNAME)   TYPE(*CHAR) LEN(10) VALUE('XXXXXXXX')
    DCL        VAR(&JOBNAME)   TYPE(*CHAR) LEN(10) VALUE('XXXXXXXX')
    DCL        VAR(&MSGDTA)    TYPE(*CHAR) LEN(200)
    DCL        VAR(&MSGID)     TYPE(*CHAR) LEN(7)

/************************************************************/
/* MONITOR GLOBAL DE ERRORES                                */
/************************************************************/
    MONMSG     MSGID(CPF0000 MCH0000) EXEC(GOTO CMDLBL(ERROR))

/************************************************************/
/* DETERMINAR BIBLIOTECAS SEGUN ENTORNO                     */
/************************************************************/
    IF         COND(&ENTORNO *EQ 'PRO') THEN(DO)
        CHGVAR     VAR(&OBJLIB) VALUE('BJMPROOBJ')
        CHGVAR     VAR(&DATLIB) VALUE('BJMPRODAT')
    ENDDO
    ELSE IF    COND(&ENTORNO *EQ 'PRE') THEN(DO)
        CHGVAR     VAR(&OBJLIB) VALUE('BJMPREOBJ')
        CHGVAR     VAR(&DATLIB) VALUE('BJMPREDAT')
    ENDDO
    ELSE IF    COND(&ENTORNO *EQ 'TEST') THEN(DO)
        CHGVAR     VAR(&OBJLIB) VALUE('BJMTSTOBJ')
        CHGVAR     VAR(&DATLIB) VALUE('BJMTSTDAT')
    ENDDO
    ELSE DO
        CHGVAR     VAR(&OBJLIB) VALUE('BJMDEVOBJ')
        CHGVAR     VAR(&DATLIB) VALUE('BJMDEVDAT')
    ENDDO

/************************************************************/
/* GESTIONAR LISTA DE BIBLIOTECAS                           */
/************************************************************/
    ADDLIBLE   LIB(&DATLIB)  POSITION(*FIRST)
    ADDLIBLE   LIB(&OBJLIB)  POSITION(*FIRST)

/************************************************************/
/* SOBREESCRITURAS DE FICHERO (si aplica)                   */
/************************************************************/
/*  OVRDBF     FILE(PFENTRAD) TOFILE(&DATLIB/PFENTRAD)     */
/*  OVRDBF     FILE(PFENTSAL) TOFILE(&DATLIB/PFENTSAL)     */

/************************************************************/
/* LANZAR TRABAJO BATCH                                     */
/************************************************************/
    SBMJOB     CMD(CALL PGM(&OBJLIB/&PGMNAME)) +
               JOB(&JOBNAME) +
               JOBQ(QBATCH) +
               OUTQ(*USRPRF) +
               MSGQ(*USRPRF) +
               JOBPTY(5) +
               LOG(4 00 *SECLVL) +
               ACGCDE(&ENTORNO)

    SNDPGMMSG  MSG('Trabajo ' *CAT &JOBNAME *CAT ' enviado a cola' +
                   ' QBATCH') +
               MSGTYPE(*INFO)

    GOTO       CMDLBL(FIN)

/************************************************************/
/* TRATAMIENTO DE ERROR                                     */
/************************************************************/
ERROR:
    RCVMSG     MSGTYPE(*EXCP) MSGDTA(&MSGDTA) MSGID(&MSGID)
    SNDPGMMSG  MSGID(CPF9898) MSGF(QCPFMSG) +
               MSGDTA('ERROR EN ' *CAT &PGMNAME *CAT +
                      ': MSGID=' *CAT &MSGID *CAT +
                      ' ' *CAT &MSGDTA) +
               MSGTYPE(*ESCAPE)

FIN:
    DLTOVR     FILE(*ALL)
    ENDPGM
