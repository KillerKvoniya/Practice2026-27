create table publishers (
publishers_id serial primary key,
publishers_name varchar(255) not null unique,
city varchar(170) not null,
founded_year smallint not null check (founded_year between 1488 and extract(year from current_date))
);

create table editions (
editions_id serial primary key,
code int not null unique,
title varchar(255) not null,
author varchar(255),
year_publication smallint not null check (year_publication between 1605 and extract(year from current_date)),
pages int not null check (pages > 0),
price numeric(10,2) not null check (price > 0),
kind varchar(255) not null check (kind in ('Книга','Журнал','Газета')), 
fk_publisher int not null references publishers(publishers_id)
);