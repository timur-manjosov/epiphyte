BEGIN TRANSACTION;
CREATE TABLE plant_state (
            guild_id      INTEGER PRIMARY KEY,
            seed          INTEGER NOT NULL,
            structure     TEXT    NOT NULL,
            step_count    INTEGER NOT NULL,
            moisture      REAL    NOT NULL,
            last_update   REAL    NOT NULL,
            channel_id    INTEGER,
            message_id    INTEGER
        );
INSERT INTO "plant_state" VALUES(1001,11,'{"seed": 11, "step_count": 3, "nodes": [{"id": 0, "parent_id": null, "x": 0.0, "y": 0.0, "angle": 90.0, "birth_step": 0, "order": 0, "state": "woody"}, {"id": 1, "parent_id": 0, "x": 0.5, "y": 10.0, "angle": 88.0, "birth_step": 1, "order": 0, "state": "woody"}, {"id": 2, "parent_id": 1, "x": 6.0, "y": 17.0, "angle": 50.0, "birth_step": 2, "order": 1, "state": "tip"}, {"id": 3, "parent_id": 1, "x": 0.8, "y": 20.0, "angle": 91.0, "birth_step": 2, "order": 0, "state": "tip"}]}',3,0.42,1782860400.0,5001,6001);
INSERT INTO "plant_state" VALUES(1002,12,'{"seed": 12, "step_count": 3, "nodes": [{"id": 0, "parent_id": null, "x": 0.0, "y": 0.0, "angle": 90.0, "birth_step": 0, "order": 0, "state": "woody"}, {"id": 1, "parent_id": 0, "x": 0.5, "y": 10.0, "angle": 88.0, "birth_step": 1, "order": 0, "state": "woody"}, {"id": 2, "parent_id": 1, "x": 6.0, "y": 17.0, "angle": 50.0, "birth_step": 2, "order": 1, "state": "dead"}, {"id": 3, "parent_id": 1, "x": 0.8, "y": 20.0, "angle": 91.0, "birth_step": 2, "order": 0, "state": "tip"}]}',3,0.05,1782856800.0,5002,NULL);
COMMIT;
