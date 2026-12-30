package br.com.rhribeiro.ai_workflow_monitor

import io.r2dbc.spi.Connection
import io.r2dbc.spi.ConnectionFactory
import io.r2dbc.spi.ConnectionFactoryMetadata
import org.junit.jupiter.api.Test
import org.reactivestreams.Publisher
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.context.ApplicationContext
import org.springframework.context.annotation.Import
import org.springframework.r2dbc.core.DatabaseClient
import org.springframework.test.web.reactive.server.WebTestClient
import org.springframework.web.reactive.DispatcherHandler
import kotlin.test.assertIs
import kotlin.test.assertTrue

@SpringBootTest(useMainMethod = SpringBootTest.UseMainMethod.ALWAYS)
@Import(AiWorkflowMonitorApplicationTests.OfflineConnectionFactory::class)
class AiWorkflowMonitorApplicationTests {

	@Test
	fun contextLoads(@Autowired context: ApplicationContext) {
		assertTrue(context.getBeansOfType(AiWorkflowMonitorApplication::class.java).isNotEmpty())
		assertTrue(context.getBeansOfType(DispatcherHandler::class.java).isNotEmpty())
		assertIs<OfflineConnectionFactory>(context.getBean(DatabaseClient::class.java).connectionFactory)
	}

	@Test
	fun openApiRemainsAvailableWithoutSwaggerUi(@Autowired context: ApplicationContext) {
		val client = WebTestClient.bindToApplicationContext(context).build()
		client.get().uri("/v3/api-docs").exchange()
			.expectStatus().isOk
			.expectBody().jsonPath("$.openapi").exists()
		client.get().uri("/swagger-ui.html").exchange().expectStatus().isNotFound
		client.get().uri("/webjars/swagger-ui/swagger-ui-bundle.js").exchange().expectStatus().isNotFound
	}

	// Spring Data needs dialect metadata at startup. Database access belongs to integration tests.
	class OfflineConnectionFactory : ConnectionFactory {
		override fun getMetadata() = ConnectionFactoryMetadata { "PostgreSQL" }

		override fun create(): Publisher<out Connection> =
			throw AssertionError("The application context test must not open a database connection")
	}
}
