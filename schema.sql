-- Support CRM Supabase schema
-- Paste this file into the Supabase SQL Editor and run it once.

create table if not exists public.tickets (
    id bigserial primary key,
    ticket_id text not null unique,
    customer_name text not null,
    customer_email text not null,
    subject text not null,
    description text not null,
    status text not null default 'Open',
    priority text not null default 'Medium',
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),

    constraint tickets_ticket_id_format_check
        check (ticket_id ~ '^TKT-[0-9]{3,}$'),
    constraint tickets_status_check
        check (status in ('Open', 'In Progress', 'Closed')),
    constraint tickets_priority_check
        check (priority in ('Low', 'Medium', 'High'))
);

create table if not exists public.notes (
    id bigserial primary key,
    ticket_id text not null,
    note_text text not null,
    created_at timestamptz not null default now(),

    constraint notes_ticket_id_fk
        foreign key (ticket_id)
        references public.tickets(ticket_id)
        on delete cascade
);

create index if not exists tickets_status_idx on public.tickets(status);
create index if not exists tickets_priority_idx on public.tickets(priority);
create index if not exists tickets_created_at_idx on public.tickets(created_at desc);
create index if not exists notes_ticket_id_idx on public.notes(ticket_id);
create index if not exists notes_created_at_idx on public.notes(created_at desc);

create or replace function public.set_updated_at()
returns trigger
language plpgsql
as $$
begin
    new.updated_at = now();
    return new;
end;
$$;

drop trigger if exists set_tickets_updated_at on public.tickets;

create trigger set_tickets_updated_at
before update on public.tickets
for each row
execute function public.set_updated_at();

create or replace function public.get_max_ticket_suffix()
returns integer
language sql
stable
as $$
    select coalesce(
        max(replace(ticket_id, 'TKT-', '')::integer),
        0
    )
    from public.tickets
    where ticket_id ~ '^TKT-[0-9]+$';
$$;
