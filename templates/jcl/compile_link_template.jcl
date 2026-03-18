//*----------------------------------------------------------------*
//* JOB     : CMPXXXXXXX                                          *
//* FUNCION : COMPILACION Y LINK-EDIT DEL PROGRAMA XXXXXXXX      *
//* AUTOR   : [SCM]                                               *
//* FECHA   : YYYY-MM-DD                                          *
//*----------------------------------------------------------------*
//CMPXXXXX JOB  (CUENTA,PROYECTO),
//             'COMPILE-LINK XXXXXXXX',
//             CLASS=A,
//             MSGCLASS=X,
//             MSGLEVEL=(1,1),
//             NOTIFY=&SYSUID,
//             REGION=0M
//*
//*----------------------------------------------------------------*
//* STEP 010 — PRE-COMPILE DB2 (solo si el programa usa DB2)      *
//*----------------------------------------------------------------*
//STEP010  EXEC PGM=DSNHPC,
//             PARM='HOST(COB2),SOURCE,XREF,FLAG(I),APOST'
//STEPLIB  DD  DSN=DSN.SDSNEXIT,DISP=SHR
//         DD  DSN=DSN.SDSNLOAD,DISP=SHR
//DBRMLIB  DD  DSN=HLQ.ENTORNO.DBRMLIB(XXXXXXXX),
//             DISP=SHR
//SYSCIN   DD  DSN=&&DSNHOUT,
//             DISP=(NEW,PASS),
//             UNIT=SYSDA,
//             SPACE=(800,(500,500))
//SYSIN    DD  DSN=HLQ.ENTORNO.COBOL(XXXXXXXX),
//             DISP=SHR
//SYSPRINT DD  SYSOUT=*
//SYSUT1   DD  UNIT=SYSDA,SPACE=(800,(500,500))
//SYSUT2   DD  UNIT=SYSDA,SPACE=(800,(500,500))
//*
//*----------------------------------------------------------------*
//* STEP 020 — COMPILACION COBOL                                   *
//*----------------------------------------------------------------*
//STEP020  EXEC PGM=IGYCRCTL,
//             COND=(8,LT,STEP010),
//             PARM='RENT,RMODE(ANY),AMODE(31),LIB,MAP,XREF,LIST,OPT(2)'
//STEPLIB  DD  DSN=IGY.V6R4M0.SIGYCOMP,DISP=SHR
//SYSLIB   DD  DSN=HLQ.ENTORNO.COPYLIB,DISP=SHR
//         DD  DSN=DSN.SDSNMACS,DISP=SHR
//SYSIN    DD  DSN=&&DSNHOUT,DISP=(OLD,DELETE)
//SYSLIN   DD  DSN=&&OBJOUT,
//             DISP=(NEW,PASS),
//             UNIT=SYSDA,
//             SPACE=(CYL,(1,1))
//SYSPRINT DD  SYSOUT=*
//SYSUT1   DD  UNIT=SYSDA,SPACE=(CYL,(1,1))
//SYSUT2   DD  UNIT=SYSDA,SPACE=(CYL,(1,1))
//SYSUT3   DD  UNIT=SYSDA,SPACE=(CYL,(1,1))
//SYSUT4   DD  UNIT=SYSDA,SPACE=(CYL,(1,1))
//SYSUT5   DD  UNIT=SYSDA,SPACE=(CYL,(1,1))
//SYSUT6   DD  UNIT=SYSDA,SPACE=(CYL,(1,1))
//SYSUT7   DD  UNIT=SYSDA,SPACE=(CYL,(1,1))
//*
//*----------------------------------------------------------------*
//* STEP 030 — LINK-EDIT                                           *
//*----------------------------------------------------------------*
//STEP030  EXEC PGM=IEWBLINK,
//             COND=(8,LT,STEP020),
//             PARM='RENT,RMODE(ANY),AMODE(31),MAP,XREF,LIST'
//SYSLIB   DD  DSN=CEE.SCEELKED,DISP=SHR
//         DD  DSN=DSN.SDSNLOAD,DISP=SHR
//SYSLMOD  DD  DSN=HLQ.ENTORNO.LOADLIB(XXXXXXXX),
//             DISP=SHR
//SYSLIN   DD  DSN=&&OBJOUT,DISP=(OLD,DELETE)
//         DD  *
  NAME XXXXXXXX(R)
/*
//SYSPRINT DD  SYSOUT=*
//SYSUT1   DD  UNIT=SYSDA,SPACE=(CYL,(1,1))
//*
//*----------------------------------------------------------------*
//* STEP 040 — BIND PACKAGE DB2 (solo si el programa usa DB2)      *
//*----------------------------------------------------------------*
//STEP040  EXEC PGM=IKJEFT01,
//             COND=(8,LT,STEP030)
//STEPLIB  DD  DSN=DSN.SDSNLOAD,DISP=SHR
//SYSTSPRT DD  SYSOUT=*
//SYSPRINT DD  SYSOUT=*
//SYSTSIN  DD  *
  DSN SYSTEM(SSID)
  BIND PACKAGE(COLECCION/XXXXXXXX) -
       MEMBER(XXXXXXXX) -
       LIBRARY('HLQ.ENTORNO.DBRMLIB') -
       ISOLATION(CS) -
       VALIDATE(BIND) -
       EXPLAIN(YES) -
       ACQUIRE(USE) -
       RELEASE(COMMIT) -
       OWNER(RACFID)
  END
/*
