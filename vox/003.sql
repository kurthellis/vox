-- Probe the three evidence IDs directly, even when a topic has many descendants.
CREATE INDEX target_tags ON classification(target,tag);
CREATE INDEX children ON tag(parent);
