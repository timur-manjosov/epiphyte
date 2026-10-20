BEGIN TRANSACTION;
CREATE TABLE author_presence (
                guild_id   INTEGER NOT NULL,
                author_id  INTEGER NOT NULL,
                weight     REAL    NOT NULL,
                last_seen  REAL    NOT NULL,
                PRIMARY KEY (guild_id, author_id)
            );
INSERT INTO "author_presence" VALUES(2003,9000009,0.5,1782864000.0);
CREATE TABLE daily_activity (
                guild_id   INTEGER NOT NULL,
                day_bucket INTEGER NOT NULL,
                count      INTEGER NOT NULL,
                PRIMARY KEY (guild_id, day_bucket)
            );
CREATE TABLE guild_command_cleanup (
                id            INTEGER NOT NULL PRIMARY KEY CHECK (id = 0),
                cleanup_done  INTEGER NOT NULL DEFAULT 0
            );
CREATE TABLE plant_state (
                guild_id      INTEGER PRIMARY KEY,
                seed          INTEGER NOT NULL,
                structure     TEXT    NOT NULL,
                step_count    INTEGER NOT NULL,
                generation    INTEGER NOT NULL DEFAULT 1,
                moisture      REAL    NOT NULL,
                last_update   REAL    NOT NULL,
                channel_id    INTEGER,
                message_id    INTEGER,
                dead_ticks    INTEGER NOT NULL DEFAULT 0,
                channel_unreachable_since REAL
            );
INSERT INTO "plant_state" VALUES(2001,21,'{"seed": 21, "step_count": 0, "generation": 1, "parent_seed": null, "lineage_blooms": 0, "stats": {"healthy_steps": 0, "bloom_steps": 0, "bloom_count": 0, "in_bloom": false, "bloom_intensity": 0.0}, "epiphyte": null, "nodes": [{"id": 0, "parent_id": null, "x": 0.0, "y": 0.0, "angle": 90.0, "birth_step": 0, "order": 0, "state": "tip", "axis_angle": 90.0}]}',0,1,0.5,1782864000.0,5021,6021,0,NULL);
INSERT INTO "plant_state" VALUES(2002,22,'{"seed": 22, "step_count": 10, "nodes": [{"id": 0,',10,1,0.5,1782864000.0,7002,NULL,0,NULL);
INSERT INTO "plant_state" VALUES(2003,22,'{"seed": 22, "step_count": 10, "generation": 1, "parent_seed": null, "lineage_blooms": 0, "stats": {"healthy_steps": 10, "bloom_steps": 0, "bloom_count": 0, "in_bloom": false, "bloom_intensity": 0.0}, "epiphyte": null, "nodes": [{"id": 0, "parent_id": null, "x": 0.0, "y": 0.0, "angle": 90.0, "birth_step": 0, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 1, "parent_id": 0, "x": 0.13813282684855677, "y": 8.280482134850638, "angle": 89.04429550827705, "birth_step": 0, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 2, "parent_id": 2, "x": -0.22207917433159735, "y": 17.12982780851035, "angle": 92.33093392688129, "birth_step": 2, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 3, "parent_id": 2, "x": -0.6184746112199979, "y": 25.46082363967811, "angle": 92.72412445519932, "birth_step": 3, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 4, "parent_id": 3, "x": -0.6767625801687164, "y": 33.39821856809047, "angle": 90.42074189545848, "birth_step": 4, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 5, "parent_id": 4, "x": -0.8935806154242529, "y": 41.2881873089598, "angle": 91.57410416956176, "birth_step": 5, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 6, "parent_id": 5, "x": -0.6187375206663879, "y": 48.570375908888195, "angle": 87.8385785473767, "birth_step": 9, "order": 0, "state": "tip", "axis_angle": 90.0}]}',10,1,0.5,1782864000.0,7003,NULL,0,NULL);
INSERT INTO "plant_state" VALUES(2004,22,'{"seed": 22, "step_count": 10, "generation": 1, "parent_seed": null, "lineage_blooms": 0, "stats": {"healthy_steps": 10, "bloom_steps": 0, "bloom_count": 0, "in_bloom": false, "bloom_intensity": 0.0}, "epiphyte": null, "nodes": [{"id": 0, "parent_id": null, "x": 0.0, "y": 0.0, "angle": 90.0, "birth_step": 0, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 1, "parent_id": 0, "x": 0.13813282684855677, "y": 8.280482134850638, "angle": 89.04429550827705, "birth_step": 0, "order": 0, "state": "leafy", "axis_angle": 90.0}, {"id": 2, "parent_id": 1, "x": -0.22207917433159735, "y": 17.12982780851035, "angle": 92.33093392688129, "birth_step": 2, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 3, "parent_id": 2, "x": -0.6184746112199979, "y": 25.46082363967811, "angle": 92.72412445519932, "birth_step": 3, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 4, "parent_id": 3, "x": -0.6767625801687164, "y": 33.39821856809047, "angle": 90.42074189545848, "birth_step": 4, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 5, "parent_id": 4, "x": -0.8935806154242529, "y": 41.2881873089598, "angle": 91.57410416956176, "birth_step": 5, "order": 0, "state": "woody", "axis_angle": 90.0}, {"id": 6, "parent_id": 5, "x": -0.6187375206663879, "y": 48.570375908888195, "angle": 87.8385785473767, "birth_step": 9, "order": 0, "state": "tip", "axis_angle": 90.0}]}',10,1,0.5,1782864000.0,7004,NULL,0,NULL);
INSERT INTO "plant_state" VALUES(2005,22,'{"seed": 22, "step_count": 10, "generation": 1, "parent_seed": null, "lineage_blooms": 0, "stats": {"healthy_steps": 10, "bloom_steps": 0, "bloom_count": 0, "in_bloom": false, "bloom_intensity": 0.0}, "epiphyte": null}',10,1,0.5,1782864000.0,7005,NULL,0,NULL);
CREATE TABLE reactor_presence (
                guild_id   INTEGER NOT NULL,
                reactor_id INTEGER NOT NULL,
                weight     REAL    NOT NULL,
                last_seen  REAL    NOT NULL,
                PRIMARY KEY (guild_id, reactor_id)
            );
CREATE TABLE thread_activity (
                guild_id      INTEGER NOT NULL,
                thread_id     INTEGER NOT NULL,
                author_id     INTEGER NOT NULL,
                message_count INTEGER NOT NULL,
                first_seen    REAL    NOT NULL,
                last_seen     REAL    NOT NULL,
                PRIMARY KEY (guild_id, thread_id, author_id)
            );
CREATE TABLE voice_presence (
                guild_id   INTEGER NOT NULL,
                user_id    INTEGER NOT NULL,
                weight     REAL    NOT NULL,
                last_seen  REAL    NOT NULL,
                PRIMARY KEY (guild_id, user_id)
            );
CREATE TABLE yearly_ring (
                guild_id     INTEGER NOT NULL,
                year         INTEGER NOT NULL,
                ticks        INTEGER NOT NULL,
                moisture_sum REAL    NOT NULL,
                wood_lost    INTEGER NOT NULL,
                PRIMARY KEY (guild_id, year)
            );
COMMIT;
