workspace "Campus Parking Permit System" "Architecture model" {
    model {
        driver = person "Driver" "Requests and checks parking permits."
        officer = person "Security Officer" "Reviews parking permit requests."
        email = softwareSystem "Email Service" "Delivers notifications to security officers."

        parking = softwareSystem "Campus Parking Permit System" "Stores and processes campus parking permit requests." {
            web = container "Web App" "Shows parking options and permits." "HTML and JavaScript"
            api = container "API" "Validates requests, stores permits and queues notifications." "Python HTTP server"
            db = container "Database" "Stores domain data and pending email notifications." "SQLite" "Database"
        }

        driver -> web "Requests and views permits" "HTTPS"
        officer -> web "Reviews permits" "HTTPS"
        web -> api "Reads options and submits requests" "JSON/HTTP"
        api -> db "Reads and writes permit data and notifications" "SQL"
        api -> email "Sends pending email notifications" "SMTP"
    }
    views {
        systemContext parking "Context" {
            include *
            autoLayout lr
        }
        container parking "Containers" {
            include *
            autoLayout lr
        }
        styles {
            element "Person" {
                shape Person
                background #355878
                color #ffffff
            }
            element "Software System" {
                background #44759d
                color #ffffff
            }
            element "Container" {
                background #44759d
                color #ffffff
            }
            element "Database" {
                shape Cylinder
            }
            relationship "Relationship" {
                color #555555
            }
        }
    }
}
