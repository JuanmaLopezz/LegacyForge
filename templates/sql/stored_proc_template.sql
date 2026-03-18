--*-----------------------------------------------------------------*
--* STORED PROCEDURE : ESQUEMA.SPXXXXXXXX                           *
--* SISTEMA          : XXXXXXXXXXXXXXXX                             *
--* FUNCION          : XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX  *
--* AUTOR            : [PROGRAMADOR DB2]                            *
--* FECHA            : YYYY-MM-DD                                   *
--* VERSION          : 1.0                                          *
--*-----------------------------------------------------------------*
--* PARAMETROS:                                                     *
--*   IN  P_ENTIDAD    CHAR(4)    - Codigo de entidad               *
--*   IN  P_CUENTA     CHAR(10)   - Numero de cuenta                *
--*   OUT P_SALDO      DECIMAL(15,2) - Saldo actual                 *
--*   OUT P_SQLCODE    INTEGER    - Codigo de retorno SQL            *
--*   OUT P_MENSAJE    VARCHAR(80) - Mensaje descriptivo            *
--*-----------------------------------------------------------------*
--* MODIFICACIONES:                                                 *
--* FECHA       AUTOR         DESCRIPCION                           *
--* ----------- ------------- ------------------------------------- *
--*-----------------------------------------------------------------*

CREATE OR REPLACE PROCEDURE ESQUEMA.SPXXXXXXXX
(
    IN  P_ENTIDAD       CHAR(4),
    IN  P_CUENTA        CHAR(10),
    OUT P_SALDO         DECIMAL(15,2),
    OUT P_SQLCODE       INTEGER,
    OUT P_MENSAJE       VARCHAR(80)
)
LANGUAGE SQL
SPECIFIC ESQUEMA.SPXXXXXXXX
DETERMINISTIC
READS SQL DATA
CALLED ON NULL INPUT
COMMIT ON RETURN NO
INHERIT SPECIAL REGISTERS
BEGIN

    ------------------------------------------------------------------
    -- DECLARACION DE VARIABLES LOCALES
    ------------------------------------------------------------------
    DECLARE V_SALDO         DECIMAL(15,2) DEFAULT 0;
    DECLARE V_ESTADO        CHAR(1)       DEFAULT ' ';
    DECLARE V_SQLCODE       INTEGER       DEFAULT 0;
    DECLARE V_SQLSTATE      CHAR(5)       DEFAULT '00000';
    DECLARE V_MSG_ERROR     VARCHAR(80)   DEFAULT ' ';

    ------------------------------------------------------------------
    -- HANDLER DE EXCEPCIONES
    ------------------------------------------------------------------
    DECLARE CONTINUE HANDLER FOR SQLEXCEPTION
    BEGIN
        GET DIAGNOSTICS EXCEPTION 1
            V_SQLCODE  = DB2_RETURNED_SQLCODE,
            V_SQLSTATE = RETURNED_SQLSTATE,
            V_MSG_ERROR = MESSAGE_TEXT;
        SET P_SQLCODE  = V_SQLCODE;
        SET P_MENSAJE  = 'SQL ERROR: ' CONCAT V_MSG_ERROR;
    END;

    DECLARE CONTINUE HANDLER FOR NOT FOUND
    BEGIN
        SET P_SQLCODE = 100;
        SET P_MENSAJE = 'REGISTRO NO ENCONTRADO';
    END;

    ------------------------------------------------------------------
    -- INICIALIZACION DE PARAMETROS DE SALIDA
    ------------------------------------------------------------------
    SET P_SALDO   = 0;
    SET P_SQLCODE = 0;
    SET P_MENSAJE = ' ';

    ------------------------------------------------------------------
    -- LOGICA DE NEGOCIO
    ------------------------------------------------------------------
    SELECT  SALDO_ACTUAL,
            ESTADO_CUENTA
    INTO    V_SALDO,
            V_ESTADO
    FROM    ESQUEMA.CUENTAS
    WHERE   COD_ENTIDAD = P_ENTIDAD
    AND     NUM_CUENTA  = P_CUENTA
    WITH UR;                           -- Uncommitted Read para lecturas

    IF V_ESTADO <> 'A' THEN
        SET P_SQLCODE = -1;
        SET P_MENSAJE = 'CUENTA NO ACTIVA';
        RETURN;
    END IF;

    SET P_SALDO   = V_SALDO;
    SET P_SQLCODE = 0;
    SET P_MENSAJE = 'OK';

END@

--*-----------------------------------------------------------------*
--* GRANT DE EJECUCION                                              *
--*-----------------------------------------------------------------*
GRANT EXECUTE ON SPECIFIC PROCEDURE ESQUEMA.SPXXXXXXXX
    TO ROLE ROL_APLICACION@
