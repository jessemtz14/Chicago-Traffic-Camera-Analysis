#
# header comment! Overview, name, etc.
#
import sqlite3
import matplotlib.pyplot as plt
from datetime import datetime

##################################################################  
#
# print_stats
#
# Given a connection to the database, executes various
# SQL queries to retrieve and output basic stats.
#
def print_stats(dbConn):
    dbCursor = dbConn.cursor()
    
    print("General Statistics:")
    #redlight cameras
    dbCursor.execute("SELECT COUNT(*) FROM RedCameras;")
    row = dbCursor.fetchone()
    print("  Number of Red Light Cameras: ", f"{row[0]:,}")
    #speed cameras
    dbCursor.execute("SELECT COUNT(DISTINCT Camera_ID) FROM SpeedCameras;")
    row = dbCursor.fetchone()
    print("  Number of Speed Cameras: ", f"{row[0]:,}")
    #number of redlight camera violation entries
    dbCursor.execute("SELECT COUNT(Num_Violations) FROM RedViolations;")
    row = dbCursor.fetchone()
    print("  Number of Red Light Camera Violation Entries: ", f"{row[0]:,}")
    #number of speed camera violation entries
    dbCursor.execute("SELECT COUNT(Num_Violations) FROM SpeedViolations")
    row = dbCursor.fetchone()
    print("  Number of Speed Camera Violation Entries: ", f"{row[0]:,}")
    #range of dates in the database
    dbCursor.execute("SELECT MIN(Violation_Date), MAX(Violation_Date) FROM RedViolations")
    row = dbCursor.fetchone()
    print(f"  Range of Dates in the Database: {row[0]} - {row[1]}")
    #total number of red light camera violations
    dbCursor.execute("SELECT SUM(Num_Violations) FROM RedViolations")
    row = dbCursor.fetchone()
    print("  Total Number of Red Light Camera Violations: ", f"{row[0]:,}")
    #total number of speed camera violations
    dbCursor.execute("SELECT SUM(Num_Violations) FROM SpeedViolations")
    row = dbCursor.fetchone()
    print("  Total Number of Speed Camera Violations: ", f"{row[0]:,}")
##################################################################  
#
# command 1
#
def command_1(dbConn):
    print()
    dbCursor = dbConn.cursor()
    intersection = input("Enter the name of the intersection to find (wildcards _ and % allowed): ")
    sql = """
          SELECT
            Intersection_ID, Intersection
          FROM
            Intersections
          WHERE
            Intersection LIKE ?
          ORDER BY
            Intersection ASC
          """
    dbCursor.execute(sql, (intersection,))
    result = dbCursor.fetchall()
    if result:
        for intersection_id, intersection_name in result:
            print(f"{intersection_id} : {intersection_name}")
    else:
        print("No intersections matching that name were found.")
##################################################################
#
#command 2
#
def command_2(dbConn):
    print()
    dbCursor = dbConn.cursor()
    intersection = input("Enter the name of the intersection (no wildcards allowed): ")
    print()
    redlight = """
    SELECT
        Camera_ID, Address as cam_address
    FROM
        RedCameras
    JOIN
        Intersections
    ON
        RedCameras.Intersection_ID = Intersections.Intersection_ID
    WHERE
        Intersection LIKE ?
    ORDER BY
        Camera_ID ASC
          """
    dbCursor.execute(redlight, (intersection,))
    result = dbCursor.fetchall()
    if result:
        print("Red Light Cameras:")
        for intersection_id, address in result:
            print(f"  {intersection_id} : {address}")
    else:
        print("No red light cameras found at that intersection.")
    
    print()
    speed = """
    SELECT
        Camera_ID, Address as cam_address
    FROM
        SpeedCameras
    JOIN
        Intersections
    ON
        SpeedCameras.Intersection_ID = Intersections.Intersection_ID
    WHERE
        Intersection LIKE ?
    ORDER BY
        Camera_ID ASC
          """
    dbCursor.execute(speed, (intersection,))
    result = dbCursor.fetchall()
    if result:
        print("Speed Cameras:")
        for intersection_id, address in result:
            print(f"  {intersection_id} : {address}")
    else:
        print("No speed cameras found at that intersection.")
##################################################################
#
#command  3
#
def command_3(dbConn):
    dbCursor = dbConn.cursor()
    print()
    date = input("Enter the date that you would like to look at (format should be YYYY-MM-DD): ")
    redlight = """
    SELECT
        SUM(Num_Violations)
    FROM
        RedViolations
    WHERE
        Violation_Date LIKE ?
               """
    dbCursor.execute(redlight, (date,))
    redResult = dbCursor.fetchone()[0] or 0
    speed = """
    SELECT
        SUM(Num_Violations)
    FROM    
        SpeedViolations
    WHERE
        Violation_Date LIKE ?
            """
    dbCursor.execute(speed, (date,))
    speedResult = dbCursor.fetchone()[0] or 0

    total_violations = redResult + speedResult

    if total_violations == 0:
        print("No violations on record for that date.")
        return

    #calculate percentages for later output 
    redPercent = (redResult / total_violations) * 100
    speedPercent = (speedResult / total_violations) * 100

    #output
    print(
        "Number of Red Light Violations:",
        f"{redResult:,}",
        f"({redPercent:.3f}%)"
    )
    print(
        "Number of Speed Violations:",
        f"{speedResult:,}",
        f"({speedPercent:.3f}%)"
    )
    print("Total Number of Violations:", f"{total_violations:,}")
##################################################################
#
#command 4
#
def command_4(dbConn):
    dbCursor = dbConn.cursor()
    redCams = """
    SELECT
        Intersections.Intersection,
        Intersections.Intersection_ID,
        COUNT(RedCameras.Camera_ID) as count
    FROM
        RedCameras
    JOIN
        Intersections
    ON
        RedCameras.Intersection_ID = Intersections.Intersection_ID
    GROUP BY
        Intersections.Intersection_ID, 
        Intersections.Intersection
    ORDER BY
        count desc,
        Intersections.Intersection_ID desc;
            """
    #execute first query
    dbCursor.execute(redCams)
    redCamsResult = dbCursor.fetchall()

    totalRedLights = """
    SELECT
        COUNT(Camera_ID)
    FROM
        RedCameras
                     """
    dbCursor.execute(totalRedLights)
    totalRedLightResult = dbCursor.fetchone()[0]
    
    speedCams = """
    SELECT
        Intersections.Intersection,
        Intersections.Intersection_ID,
        COUNT(SpeedCameras.Camera_ID) as count
    FROM
        SpeedCameras
    JOIN
        Intersections
    ON
        SpeedCameras.Intersection_ID = Intersections.Intersection_ID
    GROUP BY
        Intersections.Intersection_ID, 
        Intersections.Intersection
    ORDER BY
        count desc,
        Intersections.Intersection_ID desc;
                """
    #execute speed cam query
    dbCursor.execute(speedCams)
    speedCamsResult = dbCursor.fetchall()

    totalSpeedCams = """
    SELECT
        COUNT(Camera_ID)
    FROM
        SpeedCameras
                     """
    dbCursor.execute(totalSpeedCams)
    totalSpeedCamResult = dbCursor.fetchone()[0]

    print("\nNumber of Red Light Cameras at Each Intersection")
    for intersection, intersection_id, count in redCamsResult:
        percent = (count / totalRedLightResult) * 100
        print(f"  {intersection} ({intersection_id}) : {count} ({percent:.3f}%)")
    
    print("\nNumber of Speed Cameras at Each Intersection")
    for intersection, intersection_id, count in speedCamsResult:
        percent = (count / totalSpeedCamResult) * 100
        print(f"  {intersection} ({intersection_id}) : {count} ({percent:.3f}%)")
    
##################################################################
#
# command 5
#
def command_5(dbConn):
    dbCursor = dbConn.cursor()
    print()
    year = input("Enter the year that you would like to analyze: ")
    print()
    redLight_each_intersection = """
    SELECT
        Intersections.Intersection, 
        Intersections.Intersection_ID,
        SUM(RedViolations.Num_Violations) as total
    FROM
        RedViolations
    JOIN
        RedCameras
    ON
        RedViolations.Camera_ID = RedCameras.Camera_ID
    JOIN
        Intersections
    ON
        RedCameras.Intersection_ID = Intersections.Intersection_ID
    WHERE  
        strftime('%Y', RedViolations.Violation_Date) = ? 
    GROUP BY
        Intersections.Intersection_ID
    ORDER BY
        total desc,
        Intersections.Intersection_ID desc;
                                """
    dbCursor.execute(redLight_each_intersection, (year,))
    redCamViolationsIntersections = dbCursor.fetchall()
    
    totalRedLightViolations = """
    SELECT
        SUM(Num_Violations)
    FROM
        RedViolations  
    WHERE
        strftime('%Y', Violation_Date) = ?;
                              """
    dbCursor.execute(totalRedLightViolations, (year,))
    totalRedLight = dbCursor.fetchone()[0] or 0

    SpeedViolationsIntersections = """
    SELECT
        Intersections.Intersection,
        Intersections.Intersection_ID,
        SUM(SpeedViolations.Num_Violations) as total
    FROM
        SpeedViolations
    JOIN
        SpeedCameras
    ON
        SpeedViolations.Camera_ID = SpeedCameras.Camera_ID
    JOIN
        Intersections
    ON
        SpeedCameras.Intersection_ID = Intersections.Intersection_ID
    WHERE
        strftime('%Y', SpeedViolations.Violation_Date) = ?
    GROUP BY
        Intersections.Intersection_ID
    ORDER BY
        total desc,
        Intersections.Intersection_ID desc
    """
    dbCursor.execute(SpeedViolationsIntersections, (year,))
    speedCamViolationsIntersections = dbCursor.fetchall()

    totalSpeedViolations = """
    SELECT
        SUM(Num_Violations)
    FROM
        SpeedViolations  
    WHERE
        strftime('%Y', Violation_Date) = ?;
                              """
    dbCursor.execute(totalSpeedViolations, (year,))
    totalSpeedCam = dbCursor.fetchone()[0] or 0
    

    #outputs
    print(f"Number of Red Light Violations at Each Intersection for {year}" )
    if totalRedLight == 0:
        print("No red light violations on record for that year.\n")
    else:
        for intersection, intersection_id, count in redCamViolationsIntersections:
            percent = (count / totalRedLight) * 100
            print(f"  {intersection} ({intersection_id}) : {count:,} ({percent:.3f}%)")
        print(f"Total Red Light Violations in {year} : {totalRedLight:,}\n")
    
    
    print(f"Number of Speed Violations at Each Intersection for {year}")
    if totalSpeedCam == 0:
        print("No speed violations on record for that year.")
    else:
        for intersection, intersection_id, count in speedCamViolationsIntersections:
            percent = (count / totalSpeedCam) * 100
            print(f"  {intersection} ({intersection_id}) : {count:,} ({percent:.3f}%)")
        print(f"Total Speed Violations in {year} : {totalSpeedCam:,}")

##################################################################
#
# command 6
#
def command_6(dbConn):
    dbCursor = dbConn.cursor()
    print()
    camera_id = input("Enter a camera ID: ")

    camera_id_query = """
    SELECT
        strftime('%Y', Violation_Date) as year,
        SUM(Num_Violations) as total
    FROM
        (
            SELECT
                Violation_Date,
                Num_Violations
            FROM
                RedViolations
            JOIN
                RedCameras
            ON
                RedViolations.Camera_ID = RedCameras.Camera_ID
            WHERE
                RedViolations.Camera_ID = ?
            UNION ALL
            
            SELECT
                Violation_Date,
                Num_Violations
            FROM
                SpeedViolations
            JOIN
                SpeedCameras
            ON 
                SpeedViolations.Camera_ID = SpeedCameras.Camera_ID
            WHERE 
                SpeedViolations.Camera_ID = ?
        ) v
        GROUP BY
            year
        ORDER BY
            year asc;
    """
    dbCursor.execute(camera_id_query, (camera_id, camera_id))
    violation = dbCursor.fetchall()

    if not violation:
        print("No cameras matching that ID were found in the database.")
        return
    print(f"Yearly Violations for Camera {camera_id}")
    years = []
    totals = []
    for year, total in violation:
        print(f"{year} : {total:,}")
        years.append(year)
        totals.append(total)

    plot = input("\nPlot? (y/n)")
    if plot == 'y':
        plt.figure(figsize=(10,6))
        plt.plot(years, totals)
        plt.title(f"Yearly Violations for Camera {camera_id}")
        plt.xlabel("Year")
        plt.ylabel("Number of Violations")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show(block=False)

##################################################################
#
# command 7
#
def command_7(dbConn):
    dbCursor = dbConn.cursor()
    #input prompts
    print()
    camera_id = input("Enter a camera ID: ")
    # year = input("Enter a year: ")

    camera_id_check = """
    SELECT
        1
    FROM
        (
            SELECT Camera_ID FROM RedViolations
            UNION
            SELECT Camera_ID FROM SpeedViolations
        ) as AllCams
    WHERE
        Camera_ID = ?
    """

    dbCursor.execute(camera_id_check, (camera_id,))
    containsCamera = dbCursor.fetchone()

    if not containsCamera:
        print("No cameras matching that ID were found in the database.")
        return
    #print()
    year = input("Enter a year: ")

    month = """
    SELECT
        strftime('%m', Violation_Date) as month,
        SUM(Num_Violations) as total
    FROM (
        SELECT Violation_Date, Num_Violations FROM RedViolations WHERE Camera_ID = ?
        UNION
        SELECT Violation_Date, Num_Violations FROM SpeedViolations WHERE Camera_ID = ?
    )
    WHERE
        strftime('%Y', Violation_Date) = ?
    GROUP BY
        month
    ORDER BY
        month asc
    """
    dbCursor.execute(month, (camera_id, camera_id, year))
    monthlyViolations = dbCursor.fetchall()

    # if not monthlyViolations:
    #     print(f"No violations found for Camera {camera_id} in {year}.")
    #     return
    
    print(f"Monthly Violations for Camera {camera_id} in {year}")
    months = []
    totals = []
    for month, total in monthlyViolations:
        months.append(month)
        totals.append(total)
        print(f"{month}/{year} : {total:,}")

    #print()
    plot = input("Plot? (y/n) ")
    if plot == 'y':
        plt.plot(months, totals)
        plt.title(f"Monthly Violations for Camera {camera_id} in {year}")
        plt.xlabel("Month")
        plt.ylabel("Number of Violations")
        plt.show()
##################################################################
#
#command 8
#
def command_8(dbConn):
    dbCursor = dbConn.cursor()
    print()
    year = input("Enter a year: ")

    #output the number of red light violations across all red light cameras for each day in the year
    top5_redlightCam = """
        SELECT
            Violation_Date,
            SUM(Num_Violations)
        FROM 
            RedViolations
        WHERE
            strftime('%Y', Violation_Date) = ?
        GROUP BY
            Violation_Date
        ORDER BY
            Violation_Date asc
        LIMIT
            5  
    """
    dbCursor.execute(top5_redlightCam, (year,))
    top5_redlightResult = dbCursor.fetchall()
    
    bottom5_redlightCam = """
    SELECT
        Violation_Date,
        SUM(Num_Violations)
    FROM 
        RedViolations
    WHERE
        strftime('%Y', Violation_Date) = ?
    GROUP BY
        Violation_Date
    ORDER BY
        Violation_Date desc
    LIMIT
        5
    """
    dbCursor.execute(bottom5_redlightCam, (year,))
    bottom5_redlightResult = dbCursor.fetchall()

    total_redLightCam = """
    SELECT
        Violation_Date,
        SUM(Num_Violations)
    FROM 
        RedViolations
    WHERE
        strftime('%Y', Violation_Date) = ?
    GROUP BY
        Violation_Date
    ORDER BY
        Violation_Date asc
    """
    dbCursor.execute(total_redLightCam, (year,))
    fullRedlightSql = dbCursor.fetchall()

    #combine the results and reverse the second one to get the right order
    combinedRedlightResults = top5_redlightResult + bottom5_redlightResult[::-1]

    #print the results of the combined redlight camera data
    print("Red Light Violations:")
    for date, violations in combinedRedlightResults:
        print(f"{date} {violations}")


    #number of speed camera violations across all speed cameras for each day in the year
    top5_speedCam = """
    SELECT
        Violation_Date,
        SUM(Num_Violations)
    FROM 
        SpeedViolations
    WHERE
        strftime('%Y', Violation_Date) = ?
    GROUP BY
        Violation_Date
    ORDER BY
        Violation_Date asc
    LIMIT
        5
    """
    dbCursor.execute(top5_speedCam, (year,))
    top5_speedCamResult = dbCursor.fetchall()

    bottom5_speedCam = """
    SELECT
        Violation_Date,
        SUM(Num_Violations)
    FROM 
        SpeedViolations
    WHERE
        strftime('%Y', Violation_Date) = ?
    GROUP BY
        Violation_Date
    ORDER BY
        Violation_Date desc
    LIMIT
        5
    """
    dbCursor.execute(bottom5_speedCam, (year,))
    bottom5_speedCamResult = dbCursor.fetchall()

    totalSpeed = """
    SELECT
        Violation_Date,
        SUM(Num_Violations)
    FROM 
        SpeedViolations
    WHERE
        strftime('%Y', Violation_Date) = ?
    GROUP BY
        Violation_Date
    ORDER BY
        Violation_Date asc
    """
    dbCursor.execute(totalSpeed, (year,))
    totalSpeedSql = dbCursor.fetchall()

    combinedSpeedResults = top5_speedCamResult + bottom5_speedCamResult[::-1]
        
    print("Speed Violations:")
    for date, violations in combinedSpeedResults:
        print(f"{date} {violations}")

    # redLight_days = [0] * 365
    # speed_days =[0] * 365

    x1 = list(range(365))
    y1 =[0] * 365
    x2 = list(range(365))
    y2 = [0] * 365

    for day, violation in fullRedlightSql:
        days_in_year = datetime.strptime(day, "%Y-%m-%d").timetuple().tm_yday - 1
        if 0 <= days_in_year < 365:
            y1[days_in_year] = violation

    for day, violation in totalSpeedSql:
        days_in_year = datetime.strptime(day, "%Y-%m-%d").timetuple().tm_yday - 1
        if 0 <= days_in_year < 365:
            y2[days_in_year] = violation
    
    
    print()
    plot = input("Plot? (y/n) ")
    if plot == "y":
        plt.plot(x1, y1, label = "Red Light", color = "red")
        plt.plot(x2, y2, label = "Speed", color = "orange")
        plt.title(f"Violations Each Day of {year}")
        plt.xlabel("Day")
        plt.ylabel("Number of Violations")
        plt.legend()
        plt.show(block = False)
        return
    

##################################################################
#
# main
#
dbConn = sqlite3.connect('chicago-traffic-cameras.db')

print("Project 1: Chicago Traffic Camera Analysis")
print("CS 341, Spring 2025")
print()
print("This application allows you to analyze various")
print("aspects of the Chicago traffic camera database.")
print()
print_stats(dbConn)
print()

while True:
    print("Select a menu option: ")
    print("  1. Find an intersection by name")
    print("  2. Find all cameras at an intersection")
    print("  3. Percentage of violations for a specific date")
    print("  4. Number of cameras at each intersection")
    print("  5. Number of violations at each intersection, given a year")
    print("  6. Number of violations by year, given a camera ID")
    print("  7. Number of violations by month, given a camera ID and year")
    print("  8. Compare the number of red light and speed violations, given a year")
    print("  9. Find cameras located on a street")
    print("or x to exit the program.")

    #get the users input
    user_input = input("Your choice --> ")

    #menu options based on user input
    if user_input == "1":
        command_1(dbConn)
    elif user_input == "2":
        command_2(dbConn)
    elif user_input == "3":
        command_3(dbConn)
    elif user_input == "4":
        command_4(dbConn)
    elif user_input == "5":
        command_5(dbConn)
    elif user_input == "6":
        command_6(dbConn)
    elif user_input == "7":
        command_7(dbConn)
    elif user_input == "8":
        command_8(dbConn)
    elif user_input == "x":
        print("Exiting program.")
        break
    else: #error message
        print("Error, unknown command, try again...")
    print() #whitespace
    
#
# done
#
