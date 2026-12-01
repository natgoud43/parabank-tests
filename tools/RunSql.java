import java.sql.*;

public class RunSql {
    public static void main(String[] args) throws Exception {
        String url = "jdbc:hsqldb:hsql://localhost:9001/parabank";   // the door
        try (Connection conn = DriverManager.getConnection(url, "sa", "");  // the key
             Statement st = conn.createStatement();
             ResultSet rs = st.executeQuery(args[0])) {             // the query from the command line
            int cols = rs.getMetaData().getColumnCount();
            while (rs.next()) {                                     // one printed line per row
                StringBuilder line = new StringBuilder();
                for (int i = 1; i <= cols; i++) {
                    if (i > 1) line.append('\t');                   // columns separated by TAB
                    line.append(rs.getString(i));
                }
                System.out.println(line);
            }
        }
    }
}