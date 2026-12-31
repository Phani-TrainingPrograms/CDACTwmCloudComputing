Create database if not exists taskmanager;
Use taskmanager;

Create Table if not exists tasks (
    id int not null auto_increment primary key,
    title varchar(255) not null,
    description text,
    is_completed BOOLEAN NOT NULL DEFAULT false,
    created_at timestamp not null default current_timestamp
);
