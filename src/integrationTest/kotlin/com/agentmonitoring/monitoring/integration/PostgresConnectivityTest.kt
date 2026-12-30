package com.agentmonitoring.monitoring.integration

import io.r2dbc.spi.ConnectionFactories
import io.r2dbc.spi.ConnectionFactoryOptions
import org.junit.jupiter.api.Test
import org.springframework.r2dbc.core.DatabaseClient
import org.testcontainers.postgresql.PostgreSQLContainer
import java.time.Duration
import kotlin.test.assertEquals

class PostgresConnectivityTest {
    @Test
    fun connectsToTheContainerDatabaseOverR2dbc() {
        PostgreSQLContainer(POSTGRES_IMAGE).withDatabaseName("monitor_integration").use { postgres ->
            postgres.start()
            val database = postgres.client()
                .sql("SELECT current_database()")
                .mapValue(String::class.java)
                .one()
                .block(QUERY_TIMEOUT)

            assertEquals(postgres.databaseName, database)
        }
    }

    private fun PostgreSQLContainer.client(): DatabaseClient {
        val options = ConnectionFactoryOptions.builder()
            .option(ConnectionFactoryOptions.DRIVER, "postgresql")
            .option(ConnectionFactoryOptions.HOST, host)
            .option(ConnectionFactoryOptions.PORT, getMappedPort(PostgreSQLContainer.POSTGRESQL_PORT))
            .option(ConnectionFactoryOptions.USER, username)
            .option(ConnectionFactoryOptions.PASSWORD, password)
            .option(ConnectionFactoryOptions.DATABASE, databaseName)
            .build()
        return DatabaseClient.create(ConnectionFactories.get(options))
    }

    private companion object {
        // Official PostgreSQL 16 Alpine image, pinned for reproducible test runs.
        const val POSTGRES_IMAGE = "postgres@sha256:57c72fd2a128e416c7fcc499958864df5301e940bca0a56f58fddf30ffc07777"
        val QUERY_TIMEOUT: Duration = Duration.ofSeconds(10)
    }
}
