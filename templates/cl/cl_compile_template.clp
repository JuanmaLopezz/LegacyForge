/* Laboratorio IBM i 7.5. Propuesta sin ejecutar. LFSRC y LFTST */
/* deben existir. Nombre nuevo de objeto, fuentes en QCBLLESRC. */
PGM PARM(&MEMBER &SQL)
    DCL VAR(&MEMBER) TYPE(*CHAR) LEN(10)
    DCL VAR(&SQL) TYPE(*CHAR) LEN(1)
    IF COND(&SQL *EQ '1') THEN(DO)
        CRTSQLCBLI OBJ(LFTST/&MEMBER) SRCFILE(LFSRC/QCBLLESRC) +
                   SRCMBR(&MEMBER) OBJTYPE(*PGM) COMMIT(*CS) +
                   REPLACE(*NO)
    ENDDO
    ELSE CMD(IF COND(&SQL *EQ '0') THEN(DO))
        CRTBNDCBL PGM(LFTST/&MEMBER) SRCFILE(LFSRC/QCBLLESRC) +
                  SRCMBR(&MEMBER) REPLACE(*NO)
    ENDDO
    ELSE CMD(SNDPGMMSG MSGID(CPF9898) MSGF(QCPFMSG) +
             MSGDTA('SQL debe valer 0 o 1') MSGTYPE(*ESCAPE))
ENDPGM
