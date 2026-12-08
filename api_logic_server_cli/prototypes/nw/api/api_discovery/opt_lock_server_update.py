from flask import request, jsonify
import safrs
import logging

from database import models

app_logger = logging.getLogger("api_logic_server_app")


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators = []):

    @app.route('/opt_lock_server_update', methods=['POST'])
    def opt_lock_server_update():
        """API service: updates Category 1 twice in one transaction, with a flush between (optimistic locking test).

        Illustrates:
        * Server code (a custom service, an event) may update the same row more than once in a transaction.
          Optimistic locking checks client PATCHes against the checksum the client read; it must not reject the
          server's own second update (it did, before Dec 2026: "row altered by another user"), and the rules must
          still run on each update (no bulk query.update() workaround).

        Test it with (the second update sets the description; 'x' is rejected by a rule):

                curl -X POST 'http://localhost:5656/opt_lock_server_update?description=Soft%20drinks'
        """
        session = safrs.DB.session
        description = request.args.get('description', '')
        try:
            category = session.get(models.Category, 1)
            original = category.Description
            category.Description = f'{original} (server update)'
            session.flush()                          # first update written: the rules ran on it
            category.Description = description       # second update of the same row, same transaction
            session.commit()
            return jsonify({"result": "ok", "description": category.Description})
        except Exception as e:
            session.rollback()
            app_logger.info(f'opt_lock_server_update rejected: {e}')
            return jsonify({"result": "error", "error": str(e)}), 400
