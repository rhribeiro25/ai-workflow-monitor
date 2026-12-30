import java.security.MessageDigest

plugins {
	id("org.owasp.dependencycheck") version "13.1.0"
	kotlin("jvm") version "2.4.21"
	id("dev.detekt") version "2.0.0-alpha.8"
	kotlin("plugin.spring") version "2.4.21"
	id("org.springframework.boot") version "4.2.1"
	id("io.spring.dependency-management") version "1.1.7"
	id("org.jetbrains.kotlinx.kover") version "0.9.11"
}

group = "br.com.rhribeiro"
version = "0.0.1-SNAPSHOT"

dependencyCheck {
	failBuildOnCVSS = 7.0f
	failOnError = true
	formats = listOf("JSON", "HTML")
	suppressionFiles.add(file("gradle/verification/product-mismatches.xml").absolutePath)
	// Use NVD's full JSON feeds so local runs need no API credentials.
	nvd.datafeedUrl = "https://nvd.nist.gov/feeds/json/cve/2.0/nvdcve-2.0-{0}.json.gz"
}

val offlineScan = gradle.startParameter.isOffline

val secretScan = tasks.register<Exec>("secretScan") {
	group = "verification"
	description = "Scan tracked and non-ignored new files with checksum-pinned Gitleaks."
	commandLine("python3", "gradle/verification/secret_scan.py")
	if (offlineScan) args("--offline")
}

// Preserve separate evidence even when dependency analysis rejects a vulnerability.
tasks.named("dependencyCheckAnalyze") {
	finalizedBy(secretScan)
}

java {
	toolchain {
		languageVersion = JavaLanguageVersion.of(25)
	}
}

// The scanner identifies shaded dependencies by their inner POM. Verify the
// containing artifacts independently and never grant this exception at runtime.
pluginManager.withPlugin("dev.detekt") {
	if (JavaVersion.current() == JavaVersion.VERSION_25 && java.toolchain.languageVersion.get().asInt() == 25) {
		val approved = mapOf(
			"kotlin-analysis-api-implementation-2.5.0.jar" to
				"d59c1b37e453d0af0e03a368c2dc7270556d6ac84b30e5d98f7ce6b814254c36",
			"kotlin-analysis-api-intellij-implementation-components-2.5.0.jar" to
				"dfd5f80781ca38acab93bf5a69a6d551e3e490ee5855cdd2e5cb6d7b1b0031d1",
		)
		val exceptions = file("gradle/verification/detekt-mismatches.xml").absolutePath
		val analysisFiles = configurations.getByName("detekt").elements
		val runtimeFiles = configurations.runtimeClasspath.get().elements
		dependencyCheck.suppressionFiles.addAll(analysisFiles.zip(runtimeFiles) { tools, runtime ->
			val verified = approved.all { (name, digest) ->
				val jar = tools.singleOrNull { it.asFile.name == name }?.asFile
				jar != null && runtime.none { it.asFile.name == name } &&
					MessageDigest.getInstance("SHA-256").digest(jar.readBytes()).toHexString() == digest
			}
			if (verified) listOf(exceptions) else emptyList()
		})
	}
}

repositories {
	mavenCentral()
}

detekt {
	buildUponDefaultConfig = true
	config.setFrom("config/detekt/detekt.yml")
}

dependencies {
	implementation("org.springframework.boot:spring-boot-starter-data-r2dbc")
	implementation("org.springframework.boot:spring-boot-starter-flyway")
	implementation("org.springframework.boot:spring-boot-starter-webflux")
	implementation("io.projectreactor.kotlin:reactor-kotlin-extensions")
	implementation("org.flywaydb:flyway-database-postgresql")
	implementation("org.jetbrains.kotlin:kotlin-reflect")
	implementation("org.jetbrains.kotlinx:kotlinx-coroutines-reactor")
	implementation("org.springdoc:springdoc-openapi-starter-webflux-api:3.2.1")
	implementation("org.springframework:spring-jdbc")
	implementation("tools.jackson.module:jackson-module-kotlin")
	compileOnly("org.projectlombok:lombok")
	developmentOnly("org.springframework.boot:spring-boot-devtools")
	developmentOnly("org.springframework.boot:spring-boot-docker-compose")
	runtimeOnly("org.postgresql:postgresql")
	runtimeOnly("org.postgresql:r2dbc-postgresql")
	annotationProcessor("org.projectlombok:lombok")
	testImplementation("org.springframework.boot:spring-boot-starter-data-r2dbc-test")
	testImplementation("org.springframework.boot:spring-boot-starter-flyway-test")
	testImplementation("org.springframework.boot:spring-boot-starter-webflux-test")
	testImplementation("org.jetbrains.kotlin:kotlin-test-junit5")
	testImplementation("com.tngtech.archunit:archunit-junit6:1.5.1")
	testImplementation("org.jetbrains.kotlinx:kotlinx-coroutines-test")
	testCompileOnly("org.projectlombok:lombok")
	testRuntimeOnly("org.junit.platform:junit-platform-launcher")
	testAnnotationProcessor("org.projectlombok:lombok")
}

kotlin {
	compilerOptions {
		freeCompilerArgs.addAll("-Xjsr305=strict")
	}
}

tasks.withType<Test> {
	useJUnitPlatform()
}

tasks.test {
	useJUnitPlatform { excludeEngines("archunit") }
}

val archTest = tasks.register<Test>("archTest") {
	group = "verification"
	description = "Verify domain isolation and detect production package cycles."
	testClassesDirs = sourceSets.test.get().output.classesDirs
	classpath = sourceSets.test.get().runtimeClasspath
	useJUnitPlatform { includeEngines("archunit") }
	systemProperty("architecture.mainClasses", sourceSets.main.get().output.classesDirs.asPath)
}

tasks.check {
	dependsOn(archTest)
}

val integration = sourceSets.create("integrationTest")
configurations[integration.implementationConfigurationName].extendsFrom(configurations.testImplementation.get())
configurations[integration.runtimeOnlyConfigurationName].extendsFrom(configurations.testRuntimeOnly.get())

dependencies {
	add(integration.implementationConfigurationName, sourceSets.main.get().output)
	add(integration.implementationConfigurationName, "org.testcontainers:testcontainers-postgresql")
}

tasks.register<Test>("integrationTest") {
	group = "verification"
	description = "Verify R2DBC connectivity against disposable PostgreSQL."
	testClassesDirs = integration.output.classesDirs
	classpath = integration.runtimeClasspath
	shouldRunAfter(tasks.test)
	// A cached pass cannot establish connectivity to a fresh container.
	outputs.upToDateWhen { false }
}

// Kover is supplied by the coverage gate. Its default JVM scope treats custom test suites as production.
pluginManager.withPlugin("org.jetbrains.kotlinx.kover") {
	extensions.getByName("kover").withGroovyBuilder {
		"currentProject" {
			"sources" {
				getProperty("excludedSourceSets").withGroovyBuilder { "add"(integration.name) }
			}
		}
	}
}

kover {
	reports {
		verify {
			rule {
				minBound(95)
			}
		}
	}
}

tasks.named("koverVerify") {
	dependsOn("koverXmlReport", "koverHtmlReport")
}

tasks.check {
	dependsOn("koverVerify")
}
