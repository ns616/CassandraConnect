# Cassandra Connect

Cassandra connect is a light weight desktop app based ide to connect to cassandra instance locally or remotely.

# Tech Stack
- python 
    - PyQt for desktop
    - QtAwesome icons
    - uv package manager

# requirements

The ui should be layed out as below, left panel, query editor panel, info grid panel, result grid panel should be adustable on height or width whichever is relevant.
```
--------------------------------------------------------------------
|                       TOP CONTROLS                                |
--------------------------------------------------------------------
| LEFT PANEL |               QUERY EDITOR PANEL                     |
|            |                                                      |
|            |                                                      |
|            |                                                      |
|            |                                                      |
|            | -----------------------------------------------------|
|            |                                                      |
|------------|                 RESULT GRID PANEL                    |
|            |                                                      |
| INFO GRID  |                                                      |
|   PANEL    |                                                      |
|-------------------------------------------------------------------|
|                              STATUS                               |
|-------------------------------------------------------------------|

```
## TOP CONTROLS should have following controls
1. Add connection Button : when click opens up a pop up to create a cassandra connection
    -  Pop up should contain
        -  Connection Name Text box
        - Host Text Box
        - Port Text Box
        - Test Button
        - Save button
        - Cancel Button
        
        The save should validate that all fields are provided. 
        Once the save Button is clicked, the connection name is populated in LEFT PANEL
2. Keyspace Dropdown: populated with keyspaces from the selected connection. Upon selection the tool should use the selected keyspace immediately. If another connection is selected from left panel it should immediately populated fresh set of keyspace from the new connection

3. Execute Button: To execute the query in query editor
4. Stop: to stop the query running
5. Export: to Export current result in result grid to csv. Should bring up proper window to browse location and save
6. Save: to Save current queries in query editor panel to a .cql file. Should bring up proper window to browse location and save

## LEFT CONTROLS should have following
1. list of all the connections. each connection should have an icon of cylindrical Database in front of it.  The icons will be gray for disconnected ones and green for connected.
    - should be able to right click and connect or remove or show information (populates info grid panel for show information) 
    - removing connection should remove it from the left panel
    - once connected the Keyspace dropdown in the top control should be populated.
    - Also a tree view of the connection should start showing all the available keyspaces
    - should be able to right click on the keyspace from the tree and say Use keyspace, drop keyspace or show schema.
        - use keyspace automatically selects the same keyspace from top control as well
        - drop keyspace puts a drop keyspace query in the active editor
        - show schema populated keyspace schema in info grid panel
    - the keyspace should have a preceeding icon of a document which should be grey unless used.
    - once the keyspace is used, the icon turns green and a tree view of table should open up. The status bar should show Connection: {CONNECTIONNAME}, Keyspace: {KEYSPACE} in the right most corner
    - the table should have a table like icon
    - should be able to click on table and select show schema, select, update, delete, truncate, drop. 
        - show schema should populate table schema in info grid panel
        - select update, delete, truncate should put standard query in the active query editor
## INFO GRID PANEL
1. info grid panel displays various information about schema or table or connection

## QUERY EDITOR PANEL
1. user can write any cassandra query. the editor should support auto complete based on CQL grammar. Color code CQL based on standard SQL color
    - The autocomplete also helps to auto complete keyspaces, tablenames and column names

2. One or more query can be highlighted and executed. when highlighted only hightlighted query gets executed

3. running query will update Status bar about what happened. how many rows were affected or retrieved in the left hand side of the status bar. remember right side of status bar is reserved for connection and keyspace info.

4. if the query runs successfully and retrieves data it should display it in the result grid. the result should be able to be exported to csv file

# RESULT GRID PANEL
1. should display a table of results.
2. the table column should be flexible and can be adjusted
3. the table should be able to be scolled to see the results


# STATUS BAR
1. should display the status of what is going on