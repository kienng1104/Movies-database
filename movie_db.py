import sqlite3 as lite
import csv
import re
import pandas as pd
import argparse
import collections
import json
import glob
import math
import os
import requests
import string
import sqlite3
import sys
import time
import xml


class Movie_db(object):
    def __init__(self, db_name):
        #db_name: "cs1656-public.db"
        self.con = lite.connect(db_name)
        self.cur = self.con.cursor()
    
    #q0 is an example 
    def q0(self):
        query = '''SELECT COUNT(*) FROM Actors'''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q1(self):
        query = '''
            SELECT DISTINCT a.fname, a.lname 
            FROM Actors a
            JOIN Cast c ON a.aid = c.aid
            JOIN Movies m ON c.mid = m.mid
            WHERE m.year BETWEEN 1980 AND 1990
            AND a.aid IN (
                SELECT a2.aid
                FROM Actors a2
                JOIN Cast c2 ON a2.aid = c2.aid
                JOIN Movies m2 ON c2.mid = m2.mid
                WHERE m2.year >= 2000
            )
            ORDER BY a.lname, a.fname
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows
        

    def q2(self):
        query = '''
            SELECT title, year FROM Movies m
            WHERE m.year = (
            SELECT year
            FROM Movies
            WHERE title = 'Rogue One: A Star Wars Story')
            AND m.rank >(
            SELECT rank
            FROM Movies
            WHERE title = 'Rogue One: A Star Wars Story')
            ORDER BY title
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q3(self):
        query = '''
            SELECT a.fname, a.lname, COUNT(DISTINCT m.mid) as number_of_movies
            FROM Actors a
            JOIN Cast c ON a.aid = c.aid
            JOIN Movies m ON c.mid = m.mid
            WHERE m.title LIKE '%Star Wars%'
            GROUP BY a.aid
            ORDER BY number_of_movies DESC, a.lname, a.fname
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows


    def q4(self):
        query = '''
            SELECT a.fname, a.lname
            FROM Actors a
            JOIN Cast c ON a.aid = c.aid
            JOIN Movies m ON c.mid = m.mid
            GROUP BY a.aid, a.fname, a.lname
            HAVING MAX(m.year) < 1990
            ORDER BY a.lname, a.fname;
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q5(self):
        query = '''
            SELECT fname, lname, COUNT(m.mid) as number_of_movies
            FROM Directors d
            JOIN Movie_Director m ON d.did = m.did
            GROUP BY d.did
            ORDER BY number_of_movies DESC, d.lname, d.fname
            LIMIT 10
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q6(self):
        query = '''
            SELECT m.title, COUNT(c.aid) as number_of_cast_members
            FROM Movies m
            NATURAL JOIN Cast c
            GROUP BY m.mid
            ORDER BY number_of_cast_members DESC
            LIMIT 10 
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q7(self):
        query = '''
            SELECT m.title, SUM(CASE WHEN a.gender='Male' THEN 1 ELSE 0 END) as number_of_actors, SUM(CASE WHEN a.gender='Female' THEN 1 ELSE 0 END)as number_of_actresses
            FROM Movies m
            JOIN Cast c ON c.mid = m.mid
            JOIN Actors a ON c.aid = a.aid
            GROUP BY m.mid, m.title
            HAVING number_of_actors > number_of_actresses
            ORDER BY m.title
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q8(self):
        query = '''
            SELECT a.fname, a.lname, COUNT(DISTINCT md.did) as number_of_directors_worked_with
            FROM Actors a
            JOIN Cast c ON a.aid = c.aid
            JOIN Movie_director md ON c.mid = md.mid
            GROUP BY a.aid
            HAVING number_of_directors_worked_with >=7
            ORDER BY number_of_directors_worked_with DESC
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows


    def q9(self):
        query = '''
            SELECT a.fname, a.lname, COUNT(m.mid) as debut_movies_count
            FROM Actors a
            JOIN Cast c ON a.aid = c.aid
            JOIN Movies m ON c.mid = m.mid
            WHERE a.fname LIKE 'B%'
            AND m.year = (
                SELECT MIN(m2.year)
                FROM Movies m2
                JOIN Cast c2 ON m2.mid = c2.mid
                WHERE c2.aid = a.aid
            )
            GROUP BY a.aid
            ORDER BY debut_movies_count DESC, a.lname, a.fname
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q10(self):
        query = '''
            SELECT a.lname, m.title
            FROM Actors a
            JOIN Cast c ON a.aid = c.aid
            JOIN Movies m ON c.mid = m.mid
            JOIN Movie_Director md ON m.mid = md.mid
            JOIN Directors d ON md.did = d.did
            WHERE a.lname = d.lname AND a.fname != d.fname
            GROUP BY a.lname, m.title
            ORDER BY a.lname, m.title
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q11(self):
        query = '''
            WITH kevin_bacon AS (
                SELECT aid FROM Actors WHERE fname = 'Kevin' AND lname = 'Bacon'
            ),
            bacon_movies AS (
                SELECT DISTINCT mid FROM Cast WHERE aid IN (SELECT aid FROM kevin_bacon)
            ),
            bacon_number_1 AS (
                SELECT DISTINCT a.aid, a.fname, a.lname
                FROM Actors a
                JOIN Cast c ON a.aid = c.aid
                WHERE c.mid IN (SELECT mid FROM bacon_movies)
                AND a.aid NOT IN (SELECT aid FROM kevin_bacon)
            ),
            bacon_number_2_movies AS (
                SELECT DISTINCT mid
                FROM Cast
                WHERE aid IN (SELECT aid FROM bacon_number_1)
            ),
            bacon_number_2 AS (
                SELECT DISTINCT a.aid, a.fname, a.lname
                FROM Actors a
                JOIN Cast c ON a.aid = c.aid
                WHERE c.mid IN (SELECT mid FROM bacon_number_2_movies)
                AND a.aid NOT IN (SELECT aid FROM kevin_bacon)
                AND a.aid NOT IN (SELECT aid FROM bacon_number_1)
            )
            SELECT fname, lname
            FROM bacon_number_2
            ORDER BY lname, fname
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

    def q12(self):
        query = '''
            SELECT a.fname, a.lname, COUNT(DISTINCT c.mid) as number_of_movies, AVG(m.rank) as popularity_score
            FROM Actors a
            JOIN Cast c ON a.aid = c.aid
            JOIN Movies m ON c.mid = m.mid
            GROUP BY a.aid, a.fname, a.lname
            ORDER BY popularity_score DESC, a.lname, a.fname
            LIMIT 20
        '''
        self.cur.execute(query)
        all_rows = self.cur.fetchall()
        return all_rows

if __name__ == "__main__":
    task = Movie_db("cs1656-public.db")
    rows = task.q0()
    print(rows)
    print()
    rows = task.q1()
    print(rows)
    print()
    rows = task.q2()
    print(rows)
    print()
    rows = task.q3()
    print(rows)
    print()
    rows = task.q4()
    print(rows)
    print()
    rows = task.q5()
    print(rows)
    print()
    rows = task.q6()
    print(rows)
    print()
    rows = task.q7()
    print(rows)
    print()
    rows = task.q8()
    print(rows)
    print()
    rows = task.q9()
    print(rows)
    print()
    rows = task.q10()
    print(rows)
    print()
    rows = task.q11()
    print(rows)
    print()
    rows = task.q12()
    print(rows)
    print()
