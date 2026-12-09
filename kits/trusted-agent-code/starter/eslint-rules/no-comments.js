// Local ESLint rule: ban comments except tool directives.
const ALLOWED = /^\s*(eslint-|@ts-|prettier-ignore|istanbul |c8 |#region|#endregion)/;

export default {
  meta: {
    type: "suggestion",
    schema: [],
    messages: {
      noComment:
        "Comments are banned here. If this explains a workaround, fix the root cause. If it states a rule, encode it as a type, lint rule, or test and delete the comment. If it is a real constraint, ask a human to approve an exception.",
    },
  },
  create(context) {
    const sourceCode = context.sourceCode;
    return {
      Program() {
        for (const comment of sourceCode.getAllComments()) {
          if (ALLOWED.test(comment.value)) continue;
          context.report({ loc: comment.loc, messageId: "noComment" });
        }
      },
    };
  },
};
