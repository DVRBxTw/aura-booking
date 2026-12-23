CREATE TABLE IF NOT EXISTS "BookOrder" (
 book_date timestamp NOT NULL DEFAULT now(),
 book_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 check_in_date date NOT NULL,
 check_out_date date NOT NULL CHECK (check_out_date > check_in_date),
 booker_name varchar NOT NULL, booker_phone varchar NOT NULL,
 booker_email varchar, details json, booked_rooms varchar[] NOT NULL
);
INSERT INTO "BookOrder" (check_in_date,check_out_date,booker_name,booker_phone,booked_rooms)
SELECT current_date+n,current_date+n+2,guest,'0000000000',ARRAY[room]
FROM (VALUES (2,'小松','101'),(5,'晨光','202'),(9,'小雨','301')) AS sample(n,guest,room)
WHERE NOT EXISTS (SELECT FROM "BookOrder");
