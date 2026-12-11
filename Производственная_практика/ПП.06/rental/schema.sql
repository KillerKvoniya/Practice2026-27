create table inventory (
inventory_id serial primary key,
inventory_name varchar(255) not null unique,
category varchar(170) not null,
bought_year smallint not null check (bought_year between 2000 and extract(year from current_date))
);

create table rentals (
rentals_id serial primary key,
code int not null unique,
client varchar(255) not null,
note varchar(255),
issue_date date not null check (issue_date between date '2020-01-01' and current_date),
return_date date,
amount numeric(10,2) not null check (amount > 0),
pay varchar(255) not null check (pay in ('Наличные','Карта','Перевод')),
fk_inventory int not null references inventory(inventory_id)
);