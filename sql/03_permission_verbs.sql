CREATE TABLE IF NOT EXISTS public.permission_verbs (
    uri TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT
);

INSERT INTO public.user_space_permissions (user_uri, space_uri, verb_uri) VALUES
('user:alice', 'space:acme-projects', 'verb:read'),
('user:alice', 'space:acme-projects', 'verb:write');
