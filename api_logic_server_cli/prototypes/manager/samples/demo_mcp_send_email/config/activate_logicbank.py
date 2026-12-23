import logging
import os
from logic_bank.logic_bank import LogicBank
from logic_bank.exceptions import LBActivateException

app_logger = logging.getLogger("api_logic_server_app")

def log_context():
    """ Who made the transaction, shown in each logic log line "Logic Phase: ... (session=..., user=..., request=...)".

    Called by LogicBank as each logic phase starts (LogicBank 1.36.3).  Returns None when there is no
    request (startup, test data loads) or no authenticated user (security off); the line then shows only the session.
    """
    try:
        try:
            from timers.system.timer import timer_context    # a timer run: user=timer, run=<name>@<start time>
            if timer_context.get() is not None:
                return timer_context.get()
        except ImportError:
            pass                                             # project without timers/
        from flask import has_request_context, request
        if not has_request_context():
            return None
        context = {"user": None, "request": f"{request.method} {request.path}"}   # None values are not shown
        try:
            from flask_jwt_extended import get_jwt, get_jwt_identity    # set by the API's jwt_required check when security is enabled
            context["user"] = get_jwt().get("preferred_username") or get_jwt_identity()   # Keycloak identity is an id; show the name
        except Exception:
            pass                                     # security off, or no token verified in this request
        return context
    except Exception:
        return None


def activate_logicbank(session, constraint_handler):
    
    from logic import declare_logic
            
    logic_logger = logging.getLogger('logic_logger')
    logic_logger_level = logic_logger.getEffectiveLevel()
    
    disable_rules = os.getenv('APILOGICPROJECT_DISABLE_RULES', '').lower() in ['1', 't', 'true', 'y', 'yes']
    if disable_rules:
        app_logger.info("LogicBank rules disabled")
        return

    app_logger.info("\nLogicBank Activation - declare_logic.py")
    aggregate_defaults = os.environ.get("AGGREGATE_DEFAULTS") == "True"
    all_defaults = os.environ.get("ALL_DEFAULTS") == "True"
    trans_update_locking = os.environ.get("TRANS_UPDATE_LOCKING", "ignored")
    try:          # hover activate for info
        LogicBank.activate(session=session,
                           activator=declare_logic.declare_logic,
                           constraint_event=constraint_handler,
                           aggregate_defaults=aggregate_defaults,
                           all_defaults=all_defaults,
                           trans_update_locking=trans_update_locking,
                           log_context=log_context)
    except LBActivateException as e:
        app_logger.error("\nLogic Bank Activation Error -- see https://apilogicserver.github.io/Docs/WebGenAI-CLI/#recovery-options")
        if e.invalid_rules: logic_logger.error(f"Invalid Rules:  {e.invalid_rules}")
        if e.missing_attributes: logic_logger.error(f"Missing Attrs (try als genai-utils --fixup): {e.missing_attributes}")
        app_logger.error("\n")
        if not os.environ.get("VERIFY_RULES") == "True" and not os.environ.get("WG_PROJECT") == "True":
            # WG Rule Verification, continue if VERIFY_RULES is True or inside WebGenAI
            raise e
        
    except Exception as e:
        app_logger.error(f"Logic Bank Activation Error: {e}")
        app_logger.exception(e)
        if not os.environ.get("WG_PROJECT") == "True":
            # Continue if inside WebGenAI
            # see: https://apilogicserver.github.io/Docs/WebGenAI-CLI/#wg_rules-and-ide-rules
            raise e
    logic_logger.setLevel(logic_logger_level)
    
