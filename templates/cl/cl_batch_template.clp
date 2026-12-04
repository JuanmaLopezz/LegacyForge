/* Ejemplo sin ejecutar. Compilar el CLLE con CRTBNDCL en LFTST. */
/* El operador verifica la JOBD, las autoridades y la lista de */
/* bibliotecas del trabajo antes de autorizar su envio. */
PGM
    SBMJOB CMD(CALL PGM(LFTST/LFBATCH)) JOB(LFDEMO) +
           JOBQ(LFTST/LFJOBQ)
ENDPGM
