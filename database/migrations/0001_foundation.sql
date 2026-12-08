-- MediNexus AI | Migration 0001: extensions, common functions, core entities
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  NEW.updated_at := now();
  RETURN NEW;
END;
$$;

CREATE TABLE public.facilities (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name varchar(150) NOT NULL,
  facility_type varchar(40) NOT NULL CHECK (facility_type IN
    ('hospital','clinic','pharmacy','medical_store','warehouse')),
  address text NOT NULL,
  city varchar(100),
  state varchar(100),
  postal_code varchar(20),
  latitude numeric(10,7) CHECK (latitude IS NULL OR latitude BETWEEN -90 AND 90),
  longitude numeric(10,7) CHECK (longitude IS NULL OR longitude BETWEEN -180 AND 180),
  storage_capacity numeric(14,2) CHECK (storage_capacity IS NULL OR storage_capacity >= 0),
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE public.profiles (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  auth_user_id uuid NOT NULL UNIQUE REFERENCES auth.users(id) ON DELETE CASCADE,
  full_name varchar(150) NOT NULL,
  email varchar(255) NOT NULL,
  role varchar(40) NOT NULL CHECK (role IN
    ('network_admin','facility_manager','inventory_officer','procurement_officer')),
  facility_id uuid REFERENCES public.facilities(id) ON DELETE RESTRICT,
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (role <> 'network_admin' OR facility_id IS NULL)
);

CREATE TABLE public.medicines (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name varchar(200) NOT NULL,
  generic_name varchar(200) NOT NULL,
  category varchar(100) NOT NULL DEFAULT 'uncategorized',
  unit varchar(40) NOT NULL,
  minimum_shelf_life_days integer NOT NULL DEFAULT 0 CHECK (minimum_shelf_life_days >= 0),
  storage_type varchar(40) NOT NULL DEFAULT 'room_temperature'
    CHECK (storage_type IN ('room_temperature','refrigerated','frozen','controlled')),
  description text,
  is_essential boolean NOT NULL DEFAULT false,
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (generic_name, category, unit)
);

CREATE INDEX facilities_active_idx ON public.facilities(is_active);
CREATE INDEX profiles_facility_role_idx ON public.profiles(facility_id, role);
CREATE INDEX medicines_active_name_idx ON public.medicines(is_active, name);
