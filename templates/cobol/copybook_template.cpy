      *----------------------------------------------------------------*
      * COPYBOOK : XXXXXXXXCPY                                       *
      * SISTEMA  : XXXXXXXXXXXXXXXX                                  *
      * FUNCION  : XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX  *
      * AUTOR    : [ANALISTA PROGRAMADOR]                            *
      * FECHA    : YYYY-MM-DD                                        *
      * VERSION  : 1.0                                               *
      *----------------------------------------------------------------*
      * USO:                                                         *
      *   BATCH: COPY XXXXXXXXCPY en WORKING-STORAGE SECTION         *
      *   CICS : COPY XXXXXXXXCPY en LINKAGE SECTION (COMMAREA)      *
      *----------------------------------------------------------------*
      * MODIFICACIONES:                                              *
      * FECHA       AUTOR         DESCRIPCION                        *
      * ----------- ------------- ---------------------------------- *
      *----------------------------------------------------------------*

      *================================================================*
      * AREA PRINCIPAL                                                 *
      *================================================================*
       01  XXXXXXXX-AREA.
      *-- CABECERA DE CONTROL -----------------------------------------*
           05  XXXXXXXX-CABECERA.
               10  XXXXXXXX-VERSION         PIC 9(2)   VALUE 1.
               10  XXXXXXXX-LONGITUD        PIC 9(5)   VALUE ZEROS.
               10  XXXXXXXX-TIMESTAMP       PIC X(26)  VALUE SPACES.

      *-- CLAVE / IDENTIFICADOR ---------------------------------------*
           05  XXXXXXXX-CLAVE.
               10  XXXXXXXX-ENTIDAD         PIC 9(4)   VALUE ZEROS.
               10  XXXXXXXX-CUENTA          PIC 9(10)  VALUE ZEROS.

      *-- DATOS DE NEGOCIO --------------------------------------------*
           05  XXXXXXXX-DATOS.
               10  XXXXXXXX-IMPORTE         PIC S9(13)V99 COMP-3
                                                         VALUE ZEROS.
               10  XXXXXXXX-MONEDA          PIC X(3)   VALUE SPACES.
               10  XXXXXXXX-FECHA-OPERACION PIC X(10)  VALUE SPACES.
               10  XXXXXXXX-CONCEPTO        PIC X(40)  VALUE SPACES.

      *-- CODIGO DE RESULTADO -----------------------------------------*
           05  XXXXXXXX-RESULTADO.
               10  XXXXXXXX-RC              PIC S9(4)  COMP VALUE ZEROS.
               10  XXXXXXXX-MSG-ERROR       PIC X(80)  VALUE SPACES.
               88  XXXXXXXX-OK              VALUE 0.
               88  XXXXXXXX-NO-ENCONTRADO   VALUE 4.
               88  XXXXXXXX-ERROR-GRAVE     VALUE 8 THRU 99.

      *-- FILLER RESERVA ----------------------------------------------*
           05  FILLER                       PIC X(50)  VALUE SPACES.
