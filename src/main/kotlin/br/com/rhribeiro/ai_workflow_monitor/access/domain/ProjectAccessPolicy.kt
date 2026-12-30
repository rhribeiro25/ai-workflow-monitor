package br.com.rhribeiro.ai_workflow_monitor.access.domain

@JvmInline
value class PrincipalId(val value: String)

@JvmInline
value class ProjectId(val value: String)

enum class ProjectRole { OWNER, PRODUCER }

data class ProjectGrant(
    val principal: PrincipalId,
    val project: ProjectId,
    val role: ProjectRole,
    val revoked: Boolean,
)

enum class ProjectAction {
    REGISTER_PROJECT,
    MANAGE_PRODUCER_GRANTS,
    READ_HISTORY,
    SUBSCRIBE,
    REPLAY,
    READ_EVIDENCE,
    EXPORT,
    DELETE_HISTORY,
    SUBMIT_EVENT,
    READ_RAW_CONTENT,
    ORCHESTRATE,
}

object ProjectAccessPolicy {
    /**
     * Supply the authenticated identity and current trusted grant on every call.
     * Recheck SUBSCRIBE before each live delivery. A grant never replaces payload
     * validation, evidence sanitization or confirmation of a deletion.
     */
    fun allows(
        principal: PrincipalId?,
        project: ProjectId,
        action: ProjectAction,
        grant: ProjectGrant?,
    ): Boolean {
        if (principal == null || grant == null || !grant.matches(principal, project)) return false

        return when (action) {
            ProjectAction.SUBMIT_EVENT -> grant.role == ProjectRole.PRODUCER
            ProjectAction.REGISTER_PROJECT,
            ProjectAction.MANAGE_PRODUCER_GRANTS,
            ProjectAction.READ_HISTORY,
            ProjectAction.SUBSCRIBE,
            ProjectAction.REPLAY,
            ProjectAction.READ_EVIDENCE,
            ProjectAction.EXPORT,
            ProjectAction.DELETE_HISTORY -> grant.role == ProjectRole.OWNER
            ProjectAction.READ_RAW_CONTENT, ProjectAction.ORCHESTRATE -> false
        }
    }

    private fun ProjectGrant.matches(principal: PrincipalId, project: ProjectId): Boolean =
        !revoked && this.principal == principal && this.project == project &&
            principal.value.isNotBlank() && project.value.isNotBlank()
}
