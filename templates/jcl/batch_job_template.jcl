//*----------------------------------------------------------------*
//* JOB     : XXXXXXXX                                            *
//* PROGRAMA: XXXXXXXX                                            *
//* FUNCION : XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX  *
//* AUTOR   : [PROGRAMADOR BATCH]                                 *
//* FECHA   : YYYY-MM-DD                                          *
//* VERSION : 1.0                                                 *
//*----------------------------------------------------------------*
//* ENTRADAS:                                                      *
//*   DD INFILE  : HLQ.ENTORNO.SISTEMA.FICHERO.ENTRADA            *
//* SALIDAS:                                                       *
//*   DD OUTFILE : HLQ.ENTORNO.SISTEMA.FICHERO.SALIDA             *
//*----------------------------------------------------------------*
//XXXXXXXX JOB  (CUENTA,PROYECTO),
//             'DESCRIPCION BREVE',
//             CLASS=A,
//             MSGCLASS=X,
//             MSGLEVEL=(1,1),
//             NOTIFY=&SYSUID,
//             REGION=0M
//*
//*----------------------------------------------------------------*
//* STEP 010 — EJECUCION DEL PROGRAMA                             *
//*----------------------------------------------------------------*
//STEP010  EXEC PGM=XXXXXXXX,
//             PARM=''
//STEPLIB  DD  DSN=HLQ.ENTORNO.LOADLIB,DISP=SHR
//SYSOUT   DD  SYSOUT=*
//SYSPRINT DD  SYSOUT=*
//SYSTSPRT DD  SYSOUT=*
//*
//INFILE   DD  DSN=HLQ.ENTORNO.SISTEMA.ENTRADA,
//             DISP=SHR
//*
//OUTFILE  DD  DSN=HLQ.ENTORNO.SISTEMA.SALIDA,
//             DISP=(NEW,CATLG,DELETE),
//             UNIT=SYSDA,
//             SPACE=(CYL,(10,5),RLSE),
//             DCB=(RECFM=FB,LRECL=100,BLKSIZE=0)
//*
//SYSIN    DD  *
/* PARAMETROS DE EJECUCION (si aplica)
/*
//*
//*----------------------------------------------------------------*
//* CONDICION: SI STEP010 FALLA, NOTIFICAR                        *
//*----------------------------------------------------------------*
//NOTIF010 EXEC PGM=IEBGENER,
//             COND=(0,LT,STEP010)
//SYSPRINT DD  SYSOUT=*
//SYSIN    DD  DUMMY
//SYSUT1   DD  *
  PROGRAMA XXXXXXXX FINALIZADO CON ERROR
/*
//SYSUT2   DD  SYSOUT=*
